#!/usr/bin/env python3
"""CIOS System Service Report collector (read-only).

Gathers live facts from Contabo, EC2, and Kamatera into:
  - data.recon      (facts for system_service_report.recon)
  - collector.json  (full evidence snapshot)
  - intel_input.txt (normalized Seal intel-digest input)

Reasoning/formatting lives in Recon; the intel digest block is computed by
Seal (intel_digest.seal). This collector only gathers and normalizes facts.
It changes no firewall/service state. Stdlib only.
"""
import base64
import collections
import datetime
import json
import os
import re
import sqlite3
import subprocess
import sys
import time

BASE = "/root/cios/security/recon-report"
STATE = "/root/cios/state/system-report"
SCOUT_STATE = "/root/cios/state/scout-commando"
ALERTS = "/root/cios/state/detect-alerts.jsonl"
TELEMETRY = "/root/cios/state/govban-telemetry.json"
PULL_HEALTH = "/root/cios/state/detect-pull-health.json"
QUEUE_DB = "/root/cios/queue/queue.db"
PHONE_PUB = "fE3JBe7Sie/2xDTQUw7DsmfUFOdfomC3zHgW+fQrY2Y="
MODE = (sys.argv[1] if len(sys.argv) > 1 else "daily").strip().lower()
if MODE not in ("daily", "weekly"):
    MODE = "daily"
NOW = int(time.time())
ET = datetime.timezone(datetime.timedelta(hours=-5))
SOURCES = {}

os.makedirs(BASE, exist_ok=True)
os.makedirs(STATE, exist_ok=True)


def sh(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout or ""
    except Exception:
        return ""


def ssh_ec2(cmd, timeout=60):
    return sh([
        "ssh", "-i", "/root/.ssh/cios-board-mirror", "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=accept-new",
        "ec2-user@10.8.0.2", cmd,
    ], timeout)


def ssh_kam(cmd, timeout=70):
    b64 = base64.b64encode(cmd.encode()).decode()
    remote = (
        "ssh -i ~/.ssh/id_ubuntu_watchdog -o BatchMode=yes -o ConnectTimeout=8 "
        "-o StrictHostKeyChecking=accept-new -o IdentitiesOnly=yes root@10.8.0.4 "
        f"'echo {b64} | base64 -d | bash'"
    )
    return ssh_ec2(remote, timeout)


def parse_ts(v):
    try:
        return float(v)
    except Exception:
        pass
    try:
        return datetime.datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0.0


def read_json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return {} if default is None else default


def read_jsonl(path):
    rows = []
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except Exception:
                    continue
    except Exception:
        pass
    return rows


def age_s(path):
    try:
        return NOW - int(os.path.getmtime(path))
    except Exception:
        return -1


def fmt_age(sec):
    sec = int(sec)
    if sec < 0:
        return "unknown"
    if sec < 120:
        return f"{sec}s"
    if sec < 7200:
        return f"{sec // 60}m"
    if sec < 172800:
        return f"{sec // 3600}h"
    return f"{sec // 86400}d"


def fmt_bytes(n):
    n = float(n or 0)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f}{unit}" if unit != "B" else f"{int(n)}B"
        n /= 1024
    return f"{n:.1f}TB"


def et_str(epoch):
    try:
        return datetime.datetime.fromtimestamp(int(epoch), ET).strftime("%a %b %d %H:%M ET")
    except Exception:
        return "unknown"


# ---------------- remote host facts ----------------
REMOTE_SCRIPT = r'''
hostname
echo __KERNEL__ $(uname -r)
echo __BOOT__ $(uptime -s 2>/dev/null || echo unknown)
echo __ACTIVE_SERVICES__ $(systemctl list-units --type=service --state=active --no-legend --no-pager 2>/dev/null | wc -l)
echo __FAILED_BEGIN__
systemctl --failed --no-legend --no-pager 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i ~ /\.(service|timer|socket|mount|target)$/) print $i}' | head -20
echo __FAILED_END__
echo __USER_FAILED_BEGIN__
systemctl --user list-units --state=failed --no-legend --no-pager 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i ~ /\.(service|timer|socket|mount|target)$/) print $i}' | head -20
echo __USER_FAILED_END__
echo __KEY_SERVICES__
for u in cios-govban.service cios-detect.timer cios-govban-telemetry.timer dnsmasq.service fail2ban.service; do en=$(systemctl is-enabled $u 2>/dev/null || echo not-found); case "$en" in enabled|enabled-runtime|static) echo "$u $(systemctl is-active $u 2>/dev/null || echo unknown)";; esac; done
if systemctl cat cios-scout-dafna.timer >/dev/null 2>&1; then echo "cios-scout-dafna.timer $(systemctl is-active cios-scout-dafna.timer 2>/dev/null || echo unknown)"; fi
if systemctl cat cios-system-report-daily.timer >/dev/null 2>&1; then echo "cios-system-report-daily.timer $(systemctl is-active cios-system-report-daily.timer 2>/dev/null || echo unknown)"; fi
echo __TIMERS_JSON__
systemctl list-timers --all --no-pager --output=json 2>/dev/null || echo []
echo __NFT_GOVBAN__
sudo -n nft -j list table inet cios_govban 2>/dev/null || nft -j list table inet cios_govban 2>/dev/null || echo {}
echo __NFT_CONDUCT__
sudo -n nft -j list set inet cios_conduct conduct_ban 2>/dev/null || nft -j list set inet cios_conduct conduct_ban 2>/dev/null || echo {}
echo __NFT_SPOOF__
sudo -n nft -j list table inet cios_spoof 2>/dev/null || nft -j list table inet cios_spoof 2>/dev/null || echo {}
echo __WG__
sudo -n wg show wg0 latest-handshakes 2>/dev/null || wg show wg0 latest-handshakes 2>/dev/null || true
echo __WG_TRANSFER__
sudo -n wg show wg0 transfer 2>/dev/null || wg show wg0 transfer 2>/dev/null || true
echo __END__
'''


def section(text, name, next_name=None):
    start = text.find(f"__{name}__")
    if start < 0:
        return ""
    start = text.find("\n", start)
    if start < 0:
        return ""
    start += 1
    if next_name:
        end = text.find(f"__{next_name}__", start)
        return text[start:end].strip() if end >= 0 else text[start:].strip()
    return text[start:].strip()


def nft_sets_drops(text):
    sets, drops, counters = {}, {}, {}
    try:
        d = json.loads(text or "{}")
    except Exception:
        return sets, drops, counters
    for o in d.get("nftables", []):
        s = o.get("set")
        if s:
            sets[s.get("name", "?")] = len(s.get("elem", []) or [])
        r = o.get("rule")
        if not r:
            continue
        expr = r.get("expr", []) or []
        has_drop = any("drop" in e for e in expr if isinstance(e, dict))
        packets = 0
        for e in expr:
            if isinstance(e, dict) and "counter" in e:
                packets = int((e.get("counter") or {}).get("packets") or 0)
        if packets:
            counters[f"{r.get('chain','?')}:{r.get('handle','?')}"] = packets
        if has_drop:
            for e in expr:
                if not isinstance(e, dict):
                    continue
                m = e.get("match") or {}
                right = m.get("right")
                if isinstance(right, str) and right.startswith("@"):
                    key = f"{r.get('chain','?')}:{right[1:]}"
                    drops[key] = drops.get(key, 0) + packets
    return sets, drops, counters


def set_count(text):
    try:
        d = json.loads(text or "{}")
        for o in d.get("nftables", []):
            if o.get("set"):
                return len(o["set"].get("elem", []) or [])
    except Exception:
        pass
    return 0


def set_elements(text):
    elems = []
    try:
        d = json.loads(text or "{}")
        for o in d.get("nftables", []):
            s = o.get("set")
            if not s:
                continue
            for e in s.get("elem", []) or []:
                if isinstance(e, dict) and "elem" in e:
                    elems.append(str((e.get("elem") or {}).get("val") or ""))
                else:
                    elems.append(str(e))
    except Exception:
        pass
    return elems


def parse_timers(text):
    timers = []
    try:
        rows = json.loads(text or "[]")
        if isinstance(rows, list):
            for r in rows:
                unit = r.get("unit") or r.get("activates") or ""
                nxt = r.get("next") or r.get("next_elapse") or 0
                # systemd JSON next is microseconds since epoch in some versions.
                try:
                    nxt = int(nxt)
                    if nxt > 10_000_000_000_000:
                        nxt //= 1_000_000
                except Exception:
                    nxt = 0
                if unit:
                    timers.append({"unit": unit, "next": nxt})
            return timers
    except Exception:
        pass
    # Text fallback: NEXT LEFT LAST PASSED UNIT ACTIVATES (dates are hard; keep unit only)
    for line in (text or "").splitlines():
        m = re.search(r"([A-Za-z0-9_.@-]+\.timer)\s+([A-Za-z0-9_.@-]+\.service)", line)
        if m:
            timers.append({"unit": m.group(1), "next": 0})
    return timers


def host_facts(name, runner):
    raw = runner(REMOTE_SCRIPT, 90)
    ok = "__END__" in raw and "__KERNEL__" in raw
    lines = [x.strip() for x in raw.splitlines() if x.strip()]
    hostname = lines[0] if lines else ""
    kernel_m = re.search(r"__KERNEL__\s+(\S+)", raw)
    boot_m = re.search(r"__BOOT__\s+(.+)", raw)
    active_m = re.search(r"__ACTIVE_SERVICES__\s+(\d+)", raw)
    failed = [x.strip() for x in section(raw, "FAILED_BEGIN", "FAILED_END").splitlines() if x.strip()]
    user_failed = [x.strip() for x in section(raw, "USER_FAILED_BEGIN", "USER_FAILED_END").splitlines() if x.strip()]
    key_services = {}
    for line in section(raw, "KEY_SERVICES", "TIMERS_JSON").splitlines():
        p = line.split()
        if len(p) >= 2:
            key_services[p[0]] = p[1]
    timers = parse_timers(section(raw, "TIMERS_JSON", "NFT_GOVBAN"))
    sets, drops, counters = nft_sets_drops(section(raw, "NFT_GOVBAN", "NFT_CONDUCT"))
    conduct_elems = set_elements(section(raw, "NFT_CONDUCT", "NFT_SPOOF"))
    conduct_loopback = any(e.startswith("127.") or e.startswith("10.8.0.") for e in conduct_elems)
    conduct = len([e for e in conduct_elems if not (e.startswith("127.") or e.startswith("10.8.0."))]) or set_count(section(raw, "NFT_CONDUCT", "NFT_SPOOF"))
    spoof_sets, spoof_drops, spoof_counters = nft_sets_drops(section(raw, "NFT_SPOOF", "WG"))
    wg_hs = {}
    for line in section(raw, "WG", "WG_TRANSFER").splitlines():
        p = line.split()
        if len(p) == 2:
            try:
                wg_hs[p[0]] = int(p[1])
            except Exception:
                pass
    wg_tr = {}
    for line in section(raw, "WG_TRANSFER", "END").splitlines():
        p = line.split()
        if len(p) == 3:
            try:
                wg_tr[p[0]] = (int(p[1]), int(p[2]))
            except Exception:
                pass
    return {
        "name": name, "ok": ok, "hostname": hostname,
        "kernel": kernel_m.group(1) if kernel_m else "",
        "boot": boot_m.group(1).strip() if boot_m else "",
        "active_services": int(active_m.group(1)) if active_m else 0,
        "failed": failed, "failed_n": len(failed), "user_failed": user_failed,
        "key_services": key_services, "timers": timers,
        "sets": sets, "drops": drops, "counters": counters,
        "conduct_bans": conduct, "conduct_loopback": conduct_loopback,
        "spoof_drops": spoof_drops, "spoof_counters": spoof_counters,
        "wg_hs": wg_hs, "wg_tr": wg_tr,
    }


hosts = {
    "contabo": host_facts("contabo", lambda cmd, t=90: sh(["bash", "-lc", cmd], t)),
    "ec2": host_facts("ec2", ssh_ec2),
    "kamatera": host_facts("kamatera", ssh_kam),
}
SOURCES["hosts"] = "remote systemd/nft/wg facts: Contabo local; EC2 via mesh board-mirror key; Kamatera via EC2 watchdog jump"

# Previous report snapshot for counter deltas/trends.
prev = read_json(f"{STATE}/latest-snapshot.json", {})
history = read_json(f"{STATE}/history.json", [])
if not isinstance(history, list):
    history = []


def counter_delta(host, key_prefixes, prev_host):
    cur = 0
    for k, v in (host.get("drops") or {}).items():
        if any(k.startswith(p) for p in key_prefixes):
            cur += int(v or 0)
    old = 0
    for k, v in ((prev_host or {}).get("drops") or {}).items():
        if any(k.startswith(p) for p in key_prefixes):
            old += int(v or 0)
    return max(0, cur - old) if prev_host else cur, cur


for hname, h in hosts.items():
    ph = (prev.get("hosts") or {}).get(hname, {}) if isinstance(prev, dict) else {}
    d24, cum = counter_delta(h, ("gov_input", "gov_forward", "gov_output"), ph)
    h["gov_drops_delta"] = d24
    h["gov_drops_cum"] = cum
    h["spoof_cum"] = sum(int(v or 0) for v in (h.get("spoof_counters") or {}).values())
    h["spoof_delta"] = max(0, h["spoof_cum"] - int((ph or {}).get("spoof_cum") or 0)) if ph else h["spoof_cum"]

# DAFNA + detect + telemetry.
dafna = read_json(f"{SCOUT_STATE}/latest-summary.json", {})
dafna_age = age_s(f"{SCOUT_STATE}/latest-summary.json")
alerts_raw = read_jsonl(ALERTS)
_seen = set()
alerts = []
for r in alerts_raw:
    k = (str(r.get("ts")), str(r.get("class")), str(r.get("key")))
    if k in _seen:
        continue
    _seen.add(k)
    alerts.append(r)
alerts24 = [r for r in alerts if parse_ts(r.get("ts", 0)) >= NOW - 86400]
alerts7d = [r for r in alerts if parse_ts(r.get("ts", 0)) >= NOW - 7 * 86400]
# Ban hits 24h (journal-derived; exclude TEST-NET self-probes).
banhits24 = collections.Counter()
for r in read_jsonl("/root/cios/security/ban-hits.jsonl"):
    ts = parse_ts(r.get("ts", 0))
    if ts < NOW - 86400:
        continue
    dst = str(r.get("dst") or "")
    if dst.startswith(("198.51.100.", "192.0.2.", "203.0.113.")):
        continue
    banhits24[f"{r.get('dir','?')}/{r.get('tier','?')}"] += 1
banhits24_txt = ", ".join(f"{k} {v}" for k, v in banhits24.most_common(6)) or "none"
localgov_live = os.path.exists("/root/cios/state/localgov-alerts.jsonl")
conduct_loopback_any = any(h.get("conduct_loopback") for h in hosts.values())
alert_classes24 = collections.Counter(str(r.get("class") or "unknown") for r in alerts24)
alert_classes7d = collections.Counter(str(r.get("class") or "unknown") for r in alerts7d)
telemetry = read_json(TELEMETRY, {})
pull = read_json(PULL_HEALTH, {})
pull_ok = bool(pull.get("ok")) and (NOW - parse_ts(pull.get("ts", 0)) < 900)
SOURCES["dafna"] = f"{SCOUT_STATE}/latest-summary.json"
SOURCES["detect_alerts"] = ALERTS
SOURCES["govban_telemetry"] = TELEMETRY

# Nation-threat matcher presence (program building in parallel).
nation_live = False
nation_summary = "building"
for pat in ("/root/cios/state/nation-threat.json", "/root/cios/state/nation-threat/latest.json",
            "/root/cios/security/nation-threat/latest.json"):
    if os.path.exists(pat):
        nation_live = True
        nd = read_json(pat, {})
        nation_summary = str(nd.get("summary") or nd.get("status") or "live")[:90]
        break
if not nation_live:
    nation_units = sh(["bash", "-lc", "systemctl list-unit-files --no-legend --no-pager 2>/dev/null | grep -i nation | head -5"], 20)
    nation_live = bool(nation_units.strip())
    nation_summary = "service present" if nation_live else "building (not live yet)"
SOURCES["nation"] = "nation-threat state files/systemd units if present"

# Phone + mesh from Contabo WG (never emit phone endpoint IP).
cwg_hs = hosts["contabo"].get("wg_hs") or {}
cwg_tr = hosts["contabo"].get("wg_tr") or {}
phone_hs = int(cwg_hs.get(PHONE_PUB) or 0)
phone_age = max(0, NOW - phone_hs) if phone_hs else -1
phone_rx, phone_tx = cwg_tr.get(PHONE_PUB, (0, 0))
mesh_ages = [max(0, NOW - int(v)) for k, v in cwg_hs.items() if k != PHONE_PUB and int(v or 0) > 0]
mesh_max_age = max(mesh_ages) if mesh_ages else -1
mesh_peers = len(mesh_ages)

ec2 = hosts["ec2"]
ec2_fallback_ready = bool(ec2.get("ok") and ec2.get("sets") and (ec2.get("key_services") or {}).get("dnsmasq.service") == "active")
ec2_sg_pending = True  # Known pending Adam console step; cleared by schedule_notes override when done.
notes = read_json(f"{BASE}/schedule_notes.json", {})
if isinstance(notes, dict) and notes.get("ec2_sg_51820_done") is True:
    ec2_sg_pending = False

# Queue facts (read-only sqlite).
queue = {"ok": False, "landed24": 0, "landed7d": 0, "pending": 0, "running": 0,
         "ready_pr": 0, "failed": 0, "p1_pending": 0, "p1_running": 0,
         "chains": {}, "fail_streak": -1, "last_cycle_age_s": -1}
try:
    con = sqlite3.connect(f"file:{QUEUE_DB}?mode=ro", uri=True, timeout=10)
    con.row_factory = sqlite3.Row
    q = lambda sql, args=(): con.execute(sql, args).fetchone()[0]
    queue["ok"] = True
    queue["landed24"] = int(q("SELECT COUNT(*) FROM jobs WHERE state='done' AND updated_at>=?", (NOW - 86400,)) or 0)
    queue["landed7d"] = int(q("SELECT COUNT(*) FROM jobs WHERE state='done' AND updated_at>=?", (NOW - 7 * 86400,)) or 0)
    queue["pending"] = int(q("SELECT COUNT(*) FROM jobs WHERE state='pending'") or 0)
    queue["running"] = int(q("SELECT COUNT(*) FROM jobs WHERE state='running'") or 0)
    queue["ready_pr"] = int(q("SELECT COUNT(*) FROM jobs WHERE state='ready-for-pr'") or 0)
    queue["failed"] = int(q("SELECT COUNT(*) FROM jobs WHERE state='failed'") or 0)
    queue["p1_pending"] = int(q("SELECT COUNT(*) FROM jobs WHERE priority=1 AND state='pending'") or 0)
    queue["p1_running"] = int(q("SELECT COUNT(*) FROM jobs WHERE priority=1 AND state='running'") or 0)
    try:
        meta = {r["k"]: r["v"] for r in con.execute("SELECT k, v FROM meta").fetchall()}
        queue["fail_streak"] = int(float(meta.get("fail_streak") or -1))
        queue["next_cycle_at"] = int(float(meta.get("next_cycle_at") or 0))
    except Exception:
        queue["next_cycle_at"] = 0
    chains = {
        "Recon": [10031, 10032, 10033, 10034, 10035, 10036, 10037, 10038, 10039, 10040, 10041, 10043],
        "Seal": [10049, 10050, 10051, 10052, 10053, 10054, 10055, 10056, 10059, 10060, 10368],
        "Dolphin": [10088, 10369, 10370, 10371, 10372, 10373, 10410, 10411, 10412, 10413],
        "LLMs": [10376, 10377, 10378, 10379, 10392, 10393, 10394],
        "BugHunt": [10399, 10400, 10401, 10402, 10403, 10404, 10405, 10406],
        "Intel": [10395, 10396, 10397, 10398, 10407, 10408, 10409],
        "Report": [10048, 10380],
    }
    for cname, ids in chains.items():
        marks = ",".join("?" for _ in ids)
        rows = con.execute(f"SELECT state, COUNT(*) n FROM jobs WHERE id IN ({marks}) GROUP BY state", ids).fetchall()
        st = {r["state"]: int(r["n"]) for r in rows}
        total = sum(st.values())
        done = st.get("done", 0)
        active = st.get("running", 0) + st.get("ready-for-pr", 0) + st.get("review", 0)
        pend = st.get("pending", 0)
        queue["chains"][cname] = {"done": done, "active": active, "pending": pend, "total": total, "states": st}
    con.close()
except Exception:
    pass
status_txt = sh(["bash", "-lc", "cd /root/cios/queue && python3 cq.py status 2>&1 | tail -5"], 30)
m = re.search(r"fail streak:\s*(\d+)", status_txt)
if m:
    queue["fail_streak"] = int(m.group(1))
SOURCES["queue"] = f"{QUEUE_DB} read-only + cq.py status"

# Schedule: systemd timers next 24h (CIOS-relevant) + crontab + curated notes.
schedule = []
NOTE_UNITS = ("scout-dafna", "govban-telemetry", "govban-refresh", "govban-tor",
              "govban-vpn", "system-report", "detect.timer", "bgp.timer")
by_unit = {}
for hname, h in hosts.items():
    for t in h.get("timers") or []:
        unit = str(t.get("unit") or "")
        nxt = int(t.get("next") or 0)
        if not any(x in unit for x in NOTE_UNITS):
            continue
        if nxt and not (NOW <= nxt <= NOW + 86400):
            continue
        ent = by_unit.setdefault(unit, {"epoch": nxt or NOW + 86400, "hosts": []})
        ent["hosts"].append(hname)
        if nxt and nxt < ent["epoch"]:
            ent["epoch"] = nxt
for unit, ent in by_unit.items():
    hosts_txt = "all hosts" if len(ent["hosts"]) >= 3 else "+".join(sorted(set(ent["hosts"])))
    schedule.append({"when": et_str(ent["epoch"]), "epoch": ent["epoch"],
                     "text": f"{unit} ({hosts_txt})"})
schedule.sort(key=lambda x: x.get("epoch") or NOW + 86400)
schedule = schedule[:8]
for item in (notes.get("schedule") or []) if isinstance(notes, dict) else []:
    try:
        epoch = int(item.get("epoch") or 0)
        if NOW <= epoch <= NOW + 86400:
            schedule.append({"when": et_str(epoch), "epoch": epoch, "text": str(item.get("text") or "")[:110]})
    except Exception:
        pass
schedule.sort(key=lambda x: x.get("epoch") or NOW + 86400)
schedule = schedule[:12]
SOURCES["schedule"] = "systemd list-timers (cios-*) + schedule_notes.json curated Muse crons/Adam items"

# Bug-hunt FINDING->OK state for weekly trends.
bughunt = {"findings_open": 0, "findings_total": 0, "remediation_done": 0, "remediation_total": 0}
try:
    ftxt = open("/root/cios/security/siege/bughunt/findings.txt").read()
    bughunt["findings_total"] = ftxt.count("FINDING")
    bughunt["findings_open"] = bughunt["findings_total"]
except Exception:
    pass
bh = (queue.get("chains") or {}).get("BugHunt") or {}
bughunt["remediation_done"] = int(bh.get("done") or 0)
bughunt["remediation_total"] = int(bh.get("total") or 0)
bughunt["findings_open"] = max(0, bughunt["findings_total"] - bughunt["remediation_done"])

# Seal intel input (normalized raw facts; Seal computes deltas/coverage).
sw_dossiers = read_jsonl("/root/cios/security/siege-intel/swintel/dossiers.jsonl")
sw_ids = sorted({str(d.get("software_id") or "") for d in sw_dossiers if d.get("software_id")})
sw_observed_sources = 0
sw_instances = 0
for d in sw_dossiers:
    ob = d.get("observed") or {}
    sw_instances += int(ob.get("instances") or 0)
    sw_observed_sources += int(ob.get("sources") or 0)
campaign = read_json("/root/cios/security/siege-intel/cases/campaign-latest/verdict.json", {})
feed = read_json("/root/cios/security/siege-intel/cases/feed-latest/verdict.json", {})
case_ids = []
case_hashes = {}
import hashlib
try:
    for name in sorted(os.listdir("/root/cios/security/siege-intel/cases")):
        vp = f"/root/cios/security/siege-intel/cases/{name}/verdict.json"
        if os.path.exists(vp):
            case_ids.append(name)
            case_hashes[name] = hashlib.sha256(open(vp, "rb").read()).hexdigest()[:16]
except Exception:
    pass
# Swintel coverage (permille) + families from swintel-out.txt sections.
coverage = {}
families = {}
try:
    sect = ""
    for line in open("/root/cios/security/siege-intel/swintel/swintel-out.txt"):
        line = line.strip()
        if line.startswith("=="):
            sect = line
            continue
        p = line.split("|")
        if sect == "==COVERAGE==" and len(p) >= 4:
            try:
                coverage[p[0]] = {"identified": int(p[1]), "total": int(p[2]), "permille": int(p[3])}
            except Exception:
                pass
        elif sect == "==FAMILIES==" and len(p) >= 2:
            try:
                families[p[0]] = int(p[1])
            except Exception:
                pass
except Exception:
    pass
campaign_srcs = ";".join(
    f"{s.get('src','')}:{int(s.get('attempts') or 0)}:{s.get('asn','')}"
    for s in (campaign.get("sources") or []))
feed_hit_srcs = ",".join(str(h.get("src") or "") for h in (feed.get("hits") or []))
feeds = feed.get("feeds") or {}
intel_prev = read_json(f"{STATE}/intel-prev.json", {})
with open(f"{BASE}/intel_input.txt", "w") as f:
    f.write(f"ts={NOW}\nmode={MODE}\n")
    f.write(f"sw_dossiers={len(sw_dossiers)}\nsw_ids={','.join(sw_ids)}\n")
    f.write(f"sw_instances={sw_instances}\nsw_observed_sources={sw_observed_sources}\n")
    f.write(f"case_ids={','.join(case_ids)}\n")
    f.write("case_hashes=" + ",".join(f"{k}:{v}" for k, v in sorted(case_hashes.items())) + "\n")
    f.write(f"campaign_ts={campaign.get('ts','')}\ncampaign_sources={len(campaign.get('sources') or [])}\n")
    f.write(f"campaign_total={int(campaign.get('total_hostile_lines') or 0)}\n")
    f.write(f"campaign_distinct={int(campaign.get('distinct_sources') or 0)}\n")
    f.write(f"campaign_srcs={campaign_srcs}\n")
    f.write(f"campaign_attempts={sum(int(s.get('attempts') or 0) for s in (campaign.get('sources') or []))}\n")
    f.write(f"feed_ts={feed.get('ts','')}\nfeed_hits={len(feed.get('hits') or [])}\n")
    f.write(f"feed_hit_srcs={feed_hit_srcs}\n")
    f.write(f"feed_drop_rc={int((feeds.get('spamhaus_drop') or {}).get('fetch_rc') or 0)}\n")
    f.write(f"feed_feodo_rc={int((feeds.get('feodo') or {}).get('fetch_rc') or 0)}\n")
    f.write(f"feed_observed={int(feed.get('observed_sources') or 0)}\n")
    for kind in ("sources", "ja3", "ua", "proto", "scanner_attrib"):
        f.write(f"cov_{kind}={int((coverage.get(kind) or {}).get('permille') or 0)}\n")
        f.write(f"prev_cov_{kind}={int((intel_prev.get('coverage') or {}).get(kind) or 0)}\n")
    f.write(f"prev_sw_ids={','.join(intel_prev.get('sw_ids') or [])}\n")
    f.write(f"prev_case_ids={','.join(intel_prev.get('case_ids') or [])}\n")
    prev_hashes = intel_prev.get("case_hashes") or {}
    f.write("prev_case_hashes=" + ",".join(f"{k}:{v}" for k, v in sorted(prev_hashes.items())) + "\n")
    f.write(f"prev_sw_instances={int(intel_prev.get('sw_instances') or 0)}\n")
    f.write(f"prev_campaign_attempts={int(intel_prev.get('campaign_attempts') or 0)}\n")
    f.write(f"prev_campaign_total={int(intel_prev.get('campaign_total') or 0)}\n")
    f.write(f"prev_feed_hit_srcs={','.join(intel_prev.get('feed_hit_srcs') or [])}\n")
SOURCES["seal_intel"] = "siege-intel dossiers/verdicts normalized to intel_input.txt; Seal computes digest"

# Actions / staleness facts for Recon status logic.
stale_items = []
for label, path, limit in [
    ("DAFNA summary", f"{SCOUT_STATE}/latest-summary.json", 7200),
    ("detect alerts", ALERTS, 7200),
    ("govban telemetry", TELEMETRY, 7200),
    ("classifier pull", PULL_HEALTH, 900),
]:
    a = age_s(path)
    if a < -300 or a > limit:
        stale_items.append(f"{label} age {fmt_age(a)}")
failed_all = []
for hname, h in hosts.items():
    for u in h.get("failed") or []:
        failed_all.append(f"{hname}:{u}")
    for u in h.get("user_failed") or []:
        failed_all.append(f"{hname}:user:{u}")
    if not h.get("ok"):
        failed_all.append(f"{hname}:unreachable")

adam_items = []
if ec2_sg_pending:
    adam_items.append("AWS console: add EC2 inbound UDP 51820 for phone fallback (reminder Dec 12)")
adam_items.append("Contabo billing warnings armed Dec 31 / Jan 4 / Jan 6 (renewal ~Jan 7)")
if (notes.get("adam_items") if isinstance(notes, dict) else None):
    for x in notes.get("adam_items") or []:
        adam_items.append(str(x)[:130])

# Weekly trend helpers from history snapshots.
def hist_value(days_ago, *keys):
    target = NOW - days_ago * 86400
    best = None
    for snap in history:
        if abs(int(snap.get("ts") or 0) - target) <= 129600:
            best = snap
    cur = best or {}
    for k in keys:
        if isinstance(cur, dict):
            cur = cur.get(k)
        else:
            return None
    return cur


readiness_now = 0
try:
    readiness_now = int((dafna.get("overall") or {}).get("readiness") or 0)
except Exception:
    pass
readiness_7d = hist_value(7, "readiness")
readiness_delta = (readiness_now - int(readiness_7d)) if readiness_7d is not None else 0

snapshot = {
    "ts": NOW, "mode": MODE, "hosts": hosts, "dafna_age_s": dafna_age,
    "alert_classes24": dict(alert_classes24), "alert_classes7d": dict(alert_classes7d),
    "queue": queue, "readiness": readiness_now, "bughunt": bughunt,
    "phone_age_s": phone_age, "sources": SOURCES,
}
with open(f"{STATE}/latest-snapshot.json", "w") as f:
    json.dump(snapshot, f, indent=1)
history.append({"ts": NOW, "readiness": readiness_now, "landed24": queue.get("landed24", 0),
                "alerts24": sum(alert_classes24.values()), "findings_open": bughunt["findings_open"]})
history = [x for x in history if int(x.get("ts") or 0) >= NOW - 35 * 86400][-80:]
with open(f"{STATE}/history.json", "w") as f:
    json.dump(history, f, indent=1)
with open(f"{BASE}/collector.json", "w") as f:
    json.dump(snapshot, f, indent=1)


# ---------------- emit data.recon ----------------
def b(x):
    return "true" if x else "false"


def esc(s, n=140):
    s = str(s).replace("\\", " ").replace('"', "'").replace("\n", " ")
    return s[:n]


def host_line(name):
    h = hosts[name]
    sets = h.get("sets") or {}
    key_down = sum(1 for v in (h.get("key_services") or {}).values() if v not in ("active",))
    down_names = ",".join(k for k, v in (h.get("key_services") or {}).items() if v != "active")
    return (
        f'let HOST_{name.upper()} = {{ok: {b(h.get("ok"))}, active: {int(h.get("active_services") or 0)}, '
        f'failed: {int(h.get("failed_n") or 0)}, key_down: {key_down}, key_down_names: "{esc(down_names, 160)}", kernel: "{esc(h.get("kernel") or "unknown", 40)}", '
        f'tier1: {int(sets.get("gov_tier1") or 0)}, mil: {int(sets.get("gov_mil") or 0)}, state: {int(sets.get("gov_state") or 0)}, '
        f'tor: {int(sets.get("tor_exit") or 0)}, vpn: {int(sets.get("vpn_egress") or 0)}, '
        f'gov_drops_delta: {int(h.get("gov_drops_delta") or 0)}, gov_drops_cum: {int(h.get("gov_drops_cum") or 0)}, '
        f'conduct: {int(h.get("conduct_bans") or 0)}, spoof_delta: {int(h.get("spoof_delta") or 0)}, spoof_cum: {int(h.get("spoof_cum") or 0)}}}'
    )


levels = dafna.get("levels") or {}
readiness = dafna.get("readiness") or {}
overall = dafna.get("overall") or {}
alerts24_total = sum(alert_classes24.values())
alerts7d_total = sum(alert_classes7d.values())
top_alerts = ", ".join(f"{k} {v}" for k, v in alert_classes24.most_common(6)) or "none"
top_alerts7 = ", ".join(f"{k} {v}" for k, v in alert_classes7d.most_common(6)) or "none"

out = []
out.append("# generated by collector.py — CIOS System Service Report, read-only facts")
mode_label = MODE + (" (amended)" if os.environ.get("REPORT_AMENDED") else "")
out.append(f'let META = {{ts: {NOW}, mode: "{MODE}", mode_label: "{esc(mode_label, 30)}", date_et: "{esc(et_str(NOW), 40)}", prev_present: {b(bool(prev))}}}')
out.append(host_line("contabo"))
out.append(host_line("ec2"))
out.append(host_line("kamatera"))
out.append(
    f'let SECURITY = {{alerts24: {alerts24_total}, alerts7d: {alerts7d_total}, top_alerts: "{esc(top_alerts, 180)}", '
    f'top_alerts7: "{esc(top_alerts7, 180)}", dafna_age_s: {dafna_age}, dafna_age_text: "{fmt_age(dafna_age)}", dafna_readiness: {readiness_now}, '
    f'dafna_level: "{esc(overall.get("level") or "unknown", 30)}", dafna_worst: "{esc(overall.get("worst_sector") or "unknown", 30)}", '
    f'perim: "{esc(levels.get("PERIMETER") or "?", 20)}", identity: "{esc(levels.get("IDENTITY") or "?", 20)}", '
    f'phone_sector: "{esc(levels.get("PHONE") or "?", 20)}", deception: "{esc(levels.get("DECEPTION") or "?", 20)}", '
    f'egress: "{esc(levels.get("EGRESS") or "?", 20)}", posture: "{esc(levels.get("POSTURE") or "?", 20)}", '
    f'pull_ok: {b(pull_ok)}, nation_live: {b(nation_live)}, nation_summary: "{esc(nation_summary, 100)}", '
    f'banhits24: "{esc(banhits24_txt, 140)}", localgov_live: {b(localgov_live)}, conduct_loopback: {b(conduct_loopback_any)}, '
    f'gov_hits7d: {int(telemetry.get("hits_7d") or 0)}, readiness_delta7: {readiness_delta}}}'
)
out.append(
    f'let NETWORK = {{phone_age_s: {phone_age}, phone_age_text: "{fmt_age(phone_age)}", phone_rx: "{fmt_bytes(phone_rx)}", phone_tx: "{fmt_bytes(phone_tx)}", '
    f'mesh_peers: {mesh_peers}, mesh_max_age_s: {mesh_max_age}, mesh_age_text: "{fmt_age(mesh_max_age)}", ec2_fallback_ready: {b(ec2_fallback_ready)}, '
    f'ec2_sg_pending: {b(ec2_sg_pending)}, ec2_kernel: "{esc(ec2.get("kernel") or "unknown", 40)}"}}'
)
out.append(
    f'let QUEUE = {{ok: {b(queue.get("ok"))}, landed24: {int(queue.get("landed24") or 0)}, landed7d: {int(queue.get("landed7d") or 0)}, '
    f'pending: {int(queue.get("pending") or 0)}, running: {int(queue.get("running") or 0)}, ready_pr: {int(queue.get("ready_pr") or 0)}, '
    f'failed: {int(queue.get("failed") or 0)}, p1_pending: {int(queue.get("p1_pending") or 0)}, p1_running: {int(queue.get("p1_running") or 0)}, '
    f'fail_streak: {int(queue.get("fail_streak") if queue.get("fail_streak") is not None else -1)}, '
    f'backoff_until: "{esc(et_str(int(queue.get("next_cycle_at") or 0)) if int(queue.get("next_cycle_at") or 0) > NOW else "", 40)}", '
    f'backoff_active: {b(int(queue.get("next_cycle_at") or 0) > NOW)}}}'
)
out.append("let CHAINS = [")
rows = []
for cname, c in (queue.get("chains") or {}).items():
    rows.append(f'  {{name: "{esc(cname, 30)}", done: {int(c.get("done") or 0)}, active: {int(c.get("active") or 0)}, pending: {int(c.get("pending") or 0)}, total: {int(c.get("total") or 0)}}}')
out.append(",\n".join(rows))
out.append("]")
out.append("let SCHEDULE = [")
out.append(",\n".join(f'  {{when: "{esc(s["when"], 40)}", text: "{esc(s["text"], 130)}"}}' for s in schedule))
out.append("]")
out.append("let FAILED = [")
out.append(",\n".join(f'  {{text: "{esc(x, 120)}"}}' for x in failed_all[:12]))
out.append("]")
out.append("let STALE = [")
out.append(",\n".join(f'  {{text: "{esc(x, 120)}"}}' for x in stale_items[:8]))
out.append("]")
out.append("let ADAM_ITEMS = [")
out.append(",\n".join(f'  {{text: "{esc(x, 150)}"}}' for x in adam_items[:8]))
out.append("]")
out.append(
    f'let WEEKLY = {{findings_open: {int(bughunt["findings_open"])}, findings_total: {int(bughunt["findings_total"])}, '
    f'remediation_done: {int(bughunt["remediation_done"])}, remediation_total: {int(bughunt["remediation_total"])}, '
    f'readiness_delta7: {readiness_delta}, alerts7d: {alerts7d_total}}}'
)

with open(f"{BASE}/data.recon", "w") as f:
    f.write("\n".join(out) + "\n")

print(json.dumps({
    "ts": NOW, "mode": MODE,
    "hosts_ok": {k: bool(v.get("ok")) for k, v in hosts.items()},
    "failed": failed_all[:8], "alerts24": alerts24_total,
    "queue_landed24": queue.get("landed24"), "phone_age_s": phone_age,
    "dafna_readiness": readiness_now,
}))
