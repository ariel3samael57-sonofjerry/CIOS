#!/usr/bin/env python3
"""ARP gateway-binding watcher: polls ip neigh, alerts on gateway MAC changes."""
import subprocess, json, time, sys, os
HOST = sys.argv[1] if len(sys.argv) > 1 else "host"
LOG = "/var/log/cios-arp.jsonl"
BASE = "/root/cios/security/detect/arp-baseline.json"
def neigh():
    out = subprocess.run(["ip", "neigh", "show"], capture_output=True, text=True).stdout
    d = {}
    for line in out.splitlines():
        p = line.split()
        if len(p) >= 5 and p[1] == "dev" and "lladdr" in p:
            d[p[0]] = p[p.index("lladdr")+1]
    return d
def gateway():
    out = subprocess.run(["ip", "route", "show", "default"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        p = line.split()
        if "via" in p: return p[p.index("via")+1]
    return None
def main():
    gw = gateway(); n = neigh()
    cur = {"gateway": gw, "gateway_mac": n.get(gw), "neigh": n, "ts": int(time.time())}
    if not os.path.exists(BASE):
        json.dump(cur, open(BASE, "w"), indent=1)
        with open(LOG, "a") as f: f.write(json.dumps({"ts": cur["ts"], "host": HOST, "kind": "arp", "line": f"arpwatch baseline gateway {gw} mac {cur['gateway_mac']}"}) + "\n")
        print(json.dumps({"baseline": cur})); return
    base = json.load(open(BASE))
    if cur["gateway_mac"] and base.get("gateway_mac") and cur["gateway_mac"] != base["gateway_mac"]:
        msg = f"arpwatch changed ethernet address gateway {gw}: {base['gateway_mac']} -> {cur['gateway_mac']}"
        with open(LOG, "a") as f: f.write(json.dumps({"ts": cur["ts"], "host": HOST, "kind": "arp", "line": msg}) + "\n")
        subprocess.run(["logger", "-t", "arpwatch", msg])
        print(json.dumps({"alert": msg}))
    else:
        print(json.dumps({"ok": True, "gateway": gw, "mac": cur["gateway_mac"]}))
if __name__ == "__main__": main()
