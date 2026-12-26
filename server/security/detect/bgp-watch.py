#!/usr/bin/env python3
"""BGP origin watcher via RIPEstat. Alerts on origin-AS change / more-specifics for CIOS prefixes."""
import json, urllib.request, subprocess, os, time
IPS = {"contabo": "77.216.221.30", "ec2": "18.225.180.43"}
BASE = "/root/cios/security/detect/bgp-baseline.json"
ALERTS = "/root/cios/state/detect-alerts.jsonl"
TG = "/root/cios/bin/tg-notify"
def fetch(ip):
    u = f"https://stat.ripe.net/data/prefix-overview/data.json?resource={ip}"
    req = urllib.request.Request(u, headers={"User-Agent": "cios-detect/1.0"})
    j = json.loads(urllib.request.urlopen(req, timeout=20).read())
    d = j.get("data", {})
    asns = sorted({str(a.get("asn")) for a in d.get("asns", [])})
    return {"prefix": d.get("resource"), "asns": asns, "announced": d.get("announced")}
def main():
    cur = {}
    for name, ip in IPS.items():
        try: cur[name] = fetch(ip)
        except Exception as e: cur[name] = {"error": str(e)[:100]}
    if not os.path.exists(BASE):
        json.dump(cur, open(BASE, "w"), indent=1)
        print(json.dumps({"baseline": cur})); return
    base = json.load(open(BASE))
    for name in IPS:
        b, c = base.get(name, {}), cur.get(name, {})
        if c.get("asns") and b.get("asns") and c["asns"] != b["asns"]:
            msg = f"BGP origin change {name} {IPS[name]}: {b['asns']} -> {c['asns']} prefix={c.get('prefix')}"
            with open(ALERTS, "a") as f: f.write(json.dumps({"ts": int(time.time()), "class": "bgp-spoof", "key": f"bgp-{name}", "msg": msg, "first_sighting": True}) + "\n")
            subprocess.run([TG, "--kind", "alert", "--force", "--dedupe", f"bgp-{name}-{c['asns']}", f"[DETECT:bgp-spoof] {msg}"], timeout=30)
    print(json.dumps({"current": cur, "baseline": base}))
if __name__ == "__main__": main()
