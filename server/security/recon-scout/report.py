#!/usr/bin/env python3
"""SCOUT COMMANDO (MARINER) — codename DAFNA. Patrol report builder.

Reads the Recon scout output (patrol-output.txt) + collector.json, writes
the human patrol report (MD) and latest-summary.json, and sends a Telegram
alert ONLY on new high findings (sector escalation, new campaign contact,
canary touches, listener drift, new high finding keys) versus the previous
patrol. Quiet otherwise. Propose-only: no firewall state is touched.
"""
import json, os, re, subprocess, sys, time, hashlib, datetime

BASE = "/root/cios/security/recon-scout"
STATE_DIR = "/root/cios/state/scout-commando"
TG = "/root/cios/bin/tg-notify"
os.makedirs(STATE_DIR, exist_ok=True)

now = int(time.time())
stamp = datetime.datetime.fromtimestamp(now, datetime.timezone.utc).strftime("%Y%m%d-%H%M")
stamp_h = datetime.datetime.fromtimestamp(now, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

out_txt = open(f"{BASE}/patrol-output.txt").read()
coll = json.load(open(f"{BASE}/collector.json"))
prev = {}
try:
    prev = json.load(open(f"{STATE_DIR}/latest-summary.json"))
except Exception:
    prev = {}

sectors = {}
contacts = []
findings = []
actions = []
assess = {}
deltas = []
rare = []
counts = {}
overall = {}
for line in out_txt.splitlines():
    line = line.strip()
    if line.startswith("SECTOR "):
        m = re.match(r"SECTOR (\w+) level=(\w+) readiness=(\d+)(.*)", line)
        if m:
            kv = dict(re.findall(r"(\w+)=(\S+)", m.group(4)))
            sectors[m.group(1)] = {"level": m.group(2), "readiness": int(m.group(3)), "kv": kv}
    elif line.startswith("CONTACT "):
        contacts.append(dict(re.findall(r"(\w+)=(\S+)", line[len("CONTACT "):])))
    elif line.startswith("FINDING "):
        m = re.match(r"FINDING sector=(\S+) kind=(\S+) severity=(\S+) key=(\S+) detail=(.*)", line)
        if m:
            findings.append({"sector": m.group(1), "kind": m.group(2), "severity": m.group(3),
                             "key": m.group(4), "detail": m.group(5)})
    elif line.startswith("ACTION "):
        m = re.match(r"ACTION sector=(\S+) priority=(\S+) text=(.*)", line)
        if m:
            actions.append({"sector": m.group(1), "priority": m.group(2), "text": m.group(3)})
    elif line.startswith("ASSESS "):
        p = line.split(" ", 2)
        if len(p) == 3:
            assess[p[1]] = p[2]
    elif line.startswith("DELTA "):
        deltas.append(line[len("DELTA "):])
    elif line.startswith("RARE "):
        rare.append(line[len("RARE domain="):])
    elif line.startswith("COUNTS "):
        counts = dict(re.findall(r"(\w+)=(\d+)", line))
    elif line.startswith("OVERALL "):
        overall = dict(re.findall(r"(\w+)=(\S+)", line))

LEVELS = {"quiet": 0, "watch": 1, "contact": 2, "engaged": 3}
prev_levels = prev.get("levels", {}) if isinstance(prev, dict) else {}
prev_high_keys = set(prev.get("high_keys", [])) if isinstance(prev, dict) else set()
prev_campaign_keys = set(prev.get("campaign_keys", [])) if isinstance(prev, dict) else set()
prev_canary = int(prev.get("counters", {}).get("canary_touches24", 0)) if isinstance(prev, dict) else 0

high = [f for f in findings if f["severity"] == "high"]
high_keys = sorted({f"{f['sector']}:{f['kind']}:{f['key']}" for f in high})
campaign_keys = sorted({c["ip"] for c in contacts if c.get("class") == "campaign"})
canary_now = int(coll["deception"]["canary_touches24"])

escalations = []
for s, v in sectors.items():
    pl = LEVELS.get(prev_levels.get(s, "quiet"), 0) if prev else 0
    if LEVELS[v["level"]] > pl:
        escalations.append(f"{s} {prev_levels.get(s, 'quiet')}->{v['level']}")
new_high = [k for k in high_keys if k not in prev_high_keys]
new_campaigns = [k for k in campaign_keys if k not in prev_campaign_keys]
# Per-source canary alerting belongs to the detect classifier; DAFNA alerts
# only on a canary surge (>=5 new touches in one patrol) or token use.
canary_new = (canary_now - prev_canary) >= 5
drift_new = [k for k in high_keys if ":listener-drift:" in k and k not in prev_high_keys]

alert_reasons = []
if escalations:
    alert_reasons.append("escalation: " + ", ".join(escalations))
if new_campaigns:
    alert_reasons.append("new campaign contacts: " + ", ".join(new_campaigns[:5]))
if canary_new:
    alert_reasons.append(f"canary surge {prev_canary}->{canary_now}")
if drift_new:
    alert_reasons.append("listener drift: " + ", ".join(drift_new[:3]))
other_new_high = [k for k in new_high if ":listener-drift:" not in k and ":canary-contact:" not in k]
if other_new_high and not prev:
    alert_reasons.append("first patrol high findings: " + ", ".join(other_new_high[:5]))
elif other_new_high:
    alert_reasons.append("new high findings: " + ", ".join(other_new_high[:5]))

summary = {
    "ts": now, "stamp": stamp_h, "program": "SCOUT COMMANDO (MARINER)", "codename": "DAFNA",
    "levels": {s: v["level"] for s, v in sectors.items()},
    "readiness": {s: v["readiness"] for s, v in sectors.items()},
    "overall": overall, "counts": counts,
    "counters": {"probes24": coll["perim"]["probes24"], "canary_touches24": canary_now,
                 "contacts": len(contacts), "govban_in24": coll["perim"]["govban_in24"]},
    "high_keys": high_keys, "campaign_keys": campaign_keys,
    "findings": findings, "actions": actions,
    "alert_reasons": alert_reasons,
}

# ---- patrol report (MD) ----
L = []
L.append(f"# SCOUT COMMANDO (MARINER) — codename DAFNA — patrol report {stamp_h}")
L.append("")
L.append(f"Overall readiness **{overall.get('readiness', '?')}** (weakest sector: {overall.get('worst_sector', '?')}); "
         f"highest threat level **{overall.get('level', '?')}**. Window: last 24h. "
         f"Contacts classified: {counts.get('total', len(contacts))} "
         f"(scanner {counts.get('scanner', 0)}, campaign {counts.get('campaign', 0)}, canary {counts.get('canary', 0)}, "
         f"govban {counts.get('govban', 0)}, scan {counts.get('scan', 0)}, auth-probe {counts.get('auth', 0)}, "
         f"unknown {counts.get('unknown', 0)}).")
L.append("")
L.append("## Sector board")
L.append("")
L.append("| Sector | Level | Readiness | Scout assessment |")
L.append("|---|---|---|---|")
for s in ["PERIMETER", "IDENTITY", "PHONE", "DECEPTION", "EGRESS", "POSTURE"]:
    v = sectors.get(s, {})
    L.append(f"| {s} | {v.get('level', '?')} | {v.get('readiness', '?')} | {assess.get(s, '')} |")
L.append("")
L.append("## Sector detail")
for s in ["PERIMETER", "IDENTITY", "PHONE", "DECEPTION", "EGRESS", "POSTURE"]:
    v = sectors.get(s, {})
    L.append("")
    L.append(f"### {s} — {v.get('level', '?')} (readiness {v.get('readiness', '?')})")
    kv = v.get("kv", {})
    if kv:
        L.append("- " + ", ".join(f"{k}={val}" for k, val in kv.items()))
    for f in findings:
        if f["sector"] == s:
            L.append(f"- [{f['severity']}] {f['kind']} ({f['key']}): {f['detail']}")
L.append("")
L.append("## Contacts of interest")
L.append("")
interesting = [c for c in contacts if c.get("class") in ("canary-contact", "govban-contact", "campaign", "scan", "auth-probe")]
if interesting:
    L.append("| IP | Class | Attempts | Ports | Hosts | ASN |")
    L.append("|---|---|---|---|---|---|")
    for c in interesting[:25]:
        L.append(f"| {c.get('ip')} | {c.get('class')} | {c.get('attempts')} | {c.get('ports')} | {c.get('hosts')} | {c.get('asn')} |")
else:
    L.append("No contacts above unknown/scanner background in window.")
L.append("")
L.append("## What changed since last patrol")
L.append("")
if deltas and deltas != ["none first-patrol"]:
    for d in deltas:
        L.append(f"- {d}")
else:
    L.append("- First patrol — baseline established; deltas begin next patrol.")
L.append("")
L.append("## Recommended actions (propose-only; guards dispose)")
L.append("")
if actions:
    for a in actions:
        L.append(f"- [{a['priority']}] {a['sector']}: {a['text']}")
else:
    L.append("- None. Hold position.")
L.append("")
L.append("## Evidence")
L.append("")
for k, v in coll["sources"].items():
    L.append(f"- {k}: {v}")
L.append("")
L.append("Scout doctrine: DAFNA proposes, deterministic guards dispose. No firewall state was changed by this patrol.")
report_md = "\n".join(L) + "\n"

with open(f"{STATE_DIR}/patrol-{stamp}.md", "w") as f:
    f.write(report_md)
with open(f"{STATE_DIR}/latest.md", "w") as f:
    f.write(report_md)
with open(f"{STATE_DIR}/latest-summary.json", "w") as f:
    json.dump(summary, f, indent=1)

# ---- Telegram on new high findings only ----
sent = False
if alert_reasons:
    dedupe = "scout-dafna-" + hashlib.sha256("|".join(sorted(alert_reasons)).encode()).hexdigest()[:12]
    msg = (f"[DAFNA] SCOUT COMMANDO patrol {stamp_h}: overall readiness {overall.get('readiness', '?')} "
           f"(weakest {overall.get('worst_sector', '?')}), level {overall.get('level', '?')}. "
           + "; ".join(alert_reasons)
           + f". Report: /root/cios/state/scout-commando/latest.md")
    r = subprocess.run([TG, "--kind", "alert", "--dedupe", dedupe, msg[:3900]],
                       capture_output=True, text=True, timeout=60)
    sent = r.returncode == 0
    summary["telegram"] = {"sent": sent, "dedupe": dedupe, "rc": r.returncode}
    with open(f"{STATE_DIR}/latest-summary.json", "w") as f:
        json.dump(summary, f, indent=1)

print(json.dumps({"stamp": stamp_h, "levels": summary["levels"], "overall": overall,
                  "high": len(high), "alert_reasons": alert_reasons, "telegram_sent": sent}))
