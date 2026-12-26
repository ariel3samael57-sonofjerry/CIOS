#!/usr/bin/env python3
"""Recon shadow collector (read-only). Aggregates 7 days of CIOS security
telemetry per source IP and emits data.recon for the Recon classifier.
Changes no firewall state. Stdlib only."""
import json, sqlite3, collections, datetime, os

BASE = "/root/cios/security/recon-shadow"
ATTACKS = "/root/cios/out/security/attacks.jsonl"
ALERTS = "/root/cios/state/detect-alerts.jsonl"
BANHITS = "/root/cios/security/ban-hits.jsonl"
DB = "/root/cios/state/detect.db"
CAP = 1500

CANARY_PORTS = {23, 2323, 2222, 3389, 5900, 8080, 8443, 9200, 27017, 443}
SCANNER_ASN = {398324, 398705, 394627, 399629}  # classifier.py KNOWN_SCANNERS_ASN
SCANNER_RDNS = ("shodan", "censys", "shadowserver", "greynoise", "binaryedge",
                "stretchoid", "internet-census", "rapid7", "paloaltonetworks", "cortex")
TIER_PRIO = ["MIL", "STATE", "TOR", "VPN", "T1", "T2"]

def norm_tier(t):
    if t in (1, "1"): return "T1"
    if t in (2, "2"): return "T2"
    return str(t).upper()

def parse_ts(s):
    try:
        return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception:
        try: return float(s)
        except Exception: return 0.0

# --- attacks.jsonl: find window end, then aggregate last 7 days ---
rows = []
for line in open(ATTACKS):
    line = line.strip()
    if line:
        try: rows.append(json.loads(line))
        except Exception: pass
tmax = max((parse_ts(r.get("ts", 0)) for r in rows), default=0)
cutoff = tmax - 7 * 86400

agg = {}
def rec(ip):
    return agg.setdefault(ip, {"ip": ip, "attempts": 0, "ports_set": set(), "ssh": 0,
                               "canary": 0, "svc_set": set(), "govban": 0,
                               "tiers": set(), "scanner": False, "scanner_ev": "",
                               "first": None, "last": None})

n_in_window = 0
for r in rows:
    ts = parse_ts(r.get("ts", 0))
    if ts < cutoff: continue
    n_in_window += 1
    ip = r.get("ip")
    if not ip: continue
    a = rec(ip)
    a["attempts"] += 1
    for p in (r.get("ports") or []):
        try: p = int(p)
        except Exception: continue
        a["ports_set"].add(p)
        if p == 22: a["ssh"] += 1
        if p in CANARY_PORTS: a["canary"] += 1
    if r.get("service"): a["svc_set"].add(str(r["service"]))
    a["first"] = ts if a["first"] is None else min(a["first"], ts)
    a["last"] = ts if a["last"] is None else max(a["last"], ts)

# --- ban-hits.jsonl (GOVBAN drops) ---
n_ban = 0
for line in open(BANHITS):
    line = line.strip()
    if not line: continue
    try: r = json.loads(line)
    except Exception: continue
    src = r.get("src")
    if not src: continue
    n_ban += 1
    a = rec(src)
    a["govban"] += 1
    a["tiers"].add(norm_tier(r.get("tier")))

# --- scanner evidence: classifier.py ASN/rDNS lists via enrich DB + detect-alerts ---
enrich = {}
try:
    c = sqlite3.connect(DB)
    for ip, asn, rdns in c.execute("SELECT ip, asn, rdns FROM enrich"):
        enrich[ip] = (asn or "", (rdns or "").lower())
except Exception as e:
    print(f"enrich db unavailable: {e}")

alert_scanner_ips = set()
alert_ips = set()
for line in open(ALERTS):
    line = line.strip()
    if not line: continue
    try: r = json.loads(line)
    except Exception: continue
    key = r.get("key", "")
    for pre in ("unknown-", "scan-", "scanner-", "authprobe-", "canary-", "canary-token-", "ban-"):
        if key.startswith(pre):
            ip = key[len(pre):]
            alert_ips.add(ip)
            if r.get("class") == "known-scanner": alert_scanner_ips.add(ip)
            break

for ip, a in agg.items():
    asn, rdns = enrich.get(ip, ("", ""))
    try: asn_i = int(asn) if asn else 0
    except Exception: asn_i = 0
    if asn_i in SCANNER_ASN:
        a["scanner"] = True; a["scanner_ev"] = f"asn:{asn_i}"
    elif any(s in rdns for s in SCANNER_RDNS):
        a["scanner"] = True; a["scanner_ev"] = f"rdns:{rdns}"
    if ip in alert_scanner_ips:
        a["scanner"] = True; a["scanner_ev"] = (a["scanner_ev"] + " alert:known-scanner").strip()

# --- finalize rows ---
out = []
for ip, a in agg.items():
    if a["attempts"] == 0 and a["govban"] == 0 and not a["scanner"]:
        continue
    tier = "NONE"
    for t in TIER_PRIO:
        if t in a["tiers"]: tier = t; break
    out.append({
        "ip": ip, "attempts": a["attempts"], "ports": len(a["ports_set"]),
        "ssh": a["ssh"], "canary": a["canary"], "govban": a["govban"],
        "tier": tier, "tiers": sorted(a["tiers"]), "scanner": a["scanner"],
        "scanner_ev": a["scanner_ev"],
        "svc": sorted(a["svc_set"])[0] if a["svc_set"] else "none",
        "nsvc": len(a["svc_set"]),
        "first": a["first"], "last": a["last"],
        "in_alerts": ip in alert_ips,
    })

total_ips = len(out)
def interesting(r):
    return 1 if (r["govban"] > 0 or r["scanner"] or r["canary"] > 0
                 or r["attempts"] >= 3 or r["ports"] >= 3 or r["in_alerts"]) else 0
out.sort(key=lambda r: (-(1 if r["in_alerts"] else 0), -interesting(r), -r["attempts"], -r["ports"], r["ip"]))
capped = out[:CAP]
capped_ips = {r["ip"] for r in capped}
for r in out:
    r["in_shadow"] = r["ip"] in capped_ips

# --- emit data.recon (numbers/bools/short strings only; Recon pre-tokenized) ---
def recon_row(r):
    return ('{ip: "%s", attempts: %d, ports: %d, ssh: %d, govban: %d, tier: "%s", '
            'scanner: %s, svc: "%s", canary: %d, nsvc: %d}' % (
                r["ip"], r["attempts"], r["ports"], r["ssh"], r["govban"], r["tier"],
                "true" if r["scanner"] else "false", r["svc"], r["canary"], r["nsvc"]))

with open(f"{BASE}/data.recon", "w") as f:
    f.write("# generated by collector.py - shadow telemetry, read-only\n")
    f.write("let EVENTS = [\n")
    f.write(",\n".join("  " + recon_row(r) for r in capped))
    f.write("\n]\n")

with open(f"{BASE}/aggregates.json", "w") as f:
    json.dump(out, f, indent=1)

stats = {"attacks_total_lines": len(rows), "attacks_in_7d_window": n_in_window,
         "window_end_epoch": tmax, "cutoff_epoch": cutoff,
         "ban_hits": n_ban, "distinct_ips": total_ips,
         "shadow_ips": len(capped), "capped_out": total_ips - len(capped),
         "enrich_rows": len(enrich), "alert_ips": len(alert_ips),
         "alert_scanner_ips": len(alert_scanner_ips)}
with open(f"{BASE}/collector-stats.json", "w") as f:
    json.dump(stats, f, indent=1)
print(json.dumps(stats))
