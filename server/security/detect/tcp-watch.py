#!/usr/bin/env python3
"""TCP spoof watcher (EC2 fallback for Suricata): tcpdump SYN/RST stream, TTL-shift detection."""
import subprocess, re, json, time, sys, collections
HOST = sys.argv[1] if len(sys.argv) > 1 else "ec2"
IFACE = sys.argv[2] if len(sys.argv) > 2 else "ens5"
LOG = "/var/log/cios-tcp.jsonl"
flows = {}
def log(ev):
    ev["ts"] = int(time.time()); ev["host"] = HOST; ev["kind"] = "tcp_anomaly"
    with open(LOG, "a") as f: f.write(json.dumps(ev) + "\n")
def main():
    cmd = ["tcpdump", "-i", IFACE, "-n", "-l", "-tttt", "-v", "tcp[tcpflags] & (tcp-rst|tcp-syn) != 0"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, bufsize=1)
    pat = re.compile(r"IP \(tos [^,]+, ttl (\d+),.*\) (\d+\.\d+\.\d+\.\d+)\.(\d+) > (\d+\.\d+\.\d+\.\d+)\.(\d+): Flags \[([^\]]+)\]")
    for line in p.stdout:
        m = pat.search(line)
        if not m: continue
        ttl, src, sport, dst, dport, flags = int(m.group(1)), m.group(2), m.group(3), m.group(4), m.group(5), m.group(6)
        key = (src, sport, dst, dport); rkey = (dst, dport, src, sport)
        if "S" in flags and "R" not in flags:
            flows[key] = ttl
        if "R" in flags:
            syn_ttl = flows.get(rkey) or flows.get(key)
            if syn_ttl is not None and abs(syn_ttl - ttl) > 2:
                log({"src": src, "dst": dst, "dport": dport, "anomaly": "rst-ttl-shift", "syn_ttl": syn_ttl, "rst_ttl": ttl})
            else:
                log({"src": src, "dst": dst, "dport": dport, "anomaly": "rst", "ttl": ttl})
if __name__ == "__main__": main()
