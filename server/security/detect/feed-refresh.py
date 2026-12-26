#!/usr/bin/env python3
"""Threat-feed sets: Spamhaus DROP/EDROP + abuse.ch Feodo/SSLBL -> nft feed_drop (PROTECT-carved)."""
import urllib.request, ipaddress, subprocess, json, re, sys
FEEDS = {
 "spamhaus-drop": "https://www.spamhaus.org/drop/drop.txt",
 "spamhaus-edrop": "https://www.spamhaus.org/drop/edrop.txt",
 "feodo": "https://feodotracker.abuse.ch/downloads/ipblocklist.txt",
 "sslbl": "https://sslbl.abuse.ch/blacklist/sslipblacklist.txt",
}
PROTECT = [ipaddress.ip_network(x) for x in ["87.81.0.0/16","77.216.0.0/16","10.8.0.0/24","104.16.0.0/12","172.64.0.0/13","149.154.160.0/20","99.86.0.0/16","140.82.112.0/20","20.250.0.0/16","25.25.25.0/24","25.26.27.0/24","25.129.196.0/22"]]
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "cios-detect/1.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
def main():
    nets = []
    counts = {}
    for name, url in FEEDS.items():
        try:
            txt = fetch(url); got = 0
            for line in txt.splitlines():
                line = line.strip()
                if not line or line.startswith(";") or line.startswith("#"): continue
                tok = line.split(";")[0].split()[0]
                try:
                    n = ipaddress.ip_network(tok, strict=False)
                    if n.version == 4: nets.append(n); got += 1
                except Exception: pass
            counts[name] = got
        except Exception as e:
            counts[name] = f"ERR {e}"
    # subtract PROTECT
    out = []
    for n in nets:
        pieces = [n]
        for p in PROTECT:
            new = []
            for pc in pieces:
                if pc.overlaps(p):
                    if pc.subnet_of(p): continue
                    new.extend(pc.address_exclude(p))
                else: new.append(pc)
            pieces = new
        out.extend(pieces)
    out = list(ipaddress.collapse_addresses(out))
    elems = ", ".join(str(n) for n in out)
    nft = f"flush set inet cios_conduct feed_drop\nadd element inet cios_conduct feed_drop {{ {elems} }}\n"
    open("/root/cios/security/detect/feed.nft", "w").write(nft)
    r = subprocess.run(["nft", "-f", "/root/cios/security/detect/feed.nft"], capture_output=True, text=True)
    print(json.dumps({"counts": counts, "live": len(out), "nft_rc": r.returncode, "err": r.stderr[:200]}))
if __name__ == "__main__": main()
