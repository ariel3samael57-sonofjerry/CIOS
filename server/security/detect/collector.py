#!/usr/bin/env python3
"""CIOS detect collector: emits JSONL events from local logs/conntrack/wg/canary/dnsmasq.
Run on each host; classifier on Contabo pulls via ssh. Cursor-based, stdlib only."""
import json, subprocess, re, os, sys, time, ipaddress

HOST = sys.argv[1] if len(sys.argv) > 1 else os.uname().nodename
STATE = "/root/cios/security/detect/.collector-state.json"
CANARY_LOG = "/var/log/cios-canary.jsonl"
DNS_LOG = "/var/log/cios-phone-dns.log"

def load_state():
    try: return json.load(open(STATE))
    except Exception: return {}
def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(s, open(STATE, "w"))

def emit(ev):
    ev["host"] = HOST
    print(json.dumps(ev), flush=True)

def journal(since_cursor):
    cmd = ["journalctl", "--no-pager", "-o", "json", "-q"]
    if os.environ.get("COLLECT_BACKFILL"):
        cmd += ["--since", os.environ["COLLECT_BACKFILL"]]
    elif since_cursor: cmd += ["--after-cursor", since_cursor]
    else: cmd += ["--since", "-10min"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return None
    last = None
    for line in out.splitlines():
        try: j = json.loads(line)
        except Exception: continue
        last = j.get("__CURSOR", last)
        msg = j.get("MESSAGE", "")
        if isinstance(msg, list): msg = bytes(msg).decode("utf-8", "replace")
        ts = int(j.get("__REALTIME_TIMESTAMP", 0)) // 1000000
        unit = j.get("_SYSTEMD_UNIT", "")
        # nft detect/govban/conduct kernel logs
        m = re.search(r"(DETECT-SYN|DETECT-UDP|CONDUCT-BAN|FEED-DROP|SPOOF-[A-Z0-9-]+|GOVBAN-[A-Z-]+).*?SRC=([0-9a-fA-F:.]+).*?DST=([0-9a-fA-F:.]+).*?PROTO=(\w+)(?:.*?SPT=(\d+))?(?:.*?DPT=(\d+))?", msg)
        if m:
            emit({"ts": ts, "kind": "nft", "tag": m.group(1), "src": m.group(2), "dst": m.group(3), "proto": m.group(4), "sport": m.group(5), "dport": m.group(6)})
            continue
        m = re.search(r"\[UFW BLOCK\].*?SRC=([0-9.]+).*?DST=([0-9.]+).*?PROTO=(\w+)(?:.*?SPT=(\d+))?(?:.*?DPT=(\d+))?", msg)
        if m:
            emit({"ts": ts, "kind": "nft", "tag": "UFW-BLOCK", "src": m.group(1), "dst": m.group(2), "proto": m.group(3), "sport": m.group(4), "dport": m.group(5)})
            continue
        m = re.search(r"martian source ([0-9.]+) from ([0-9.]+), on dev (\S+)", msg)
        if m:
            emit({"ts": ts, "kind": "nft", "tag": "SPOOF-MARTIAN-RP", "src": m.group(2), "dst": m.group(1), "proto": "ip", "dport": None}); continue
        if "arpwatch" in msg.lower() or "changed ethernet address" in msg:
            emit({"ts": ts, "kind": "arp", "line": msg[:220]}); continue
        # sshd events
        if "sshd" in unit or "ssh" in unit:
            mc = re.search(r"Connection from (\d+\.\d+\.\d+\.\d+) port", msg)
            if mc: journal.last_src = mc.group(1)
            m = re.search(r"Remote protocol version [\d.]+, remote software version (.+)$", msg)
            if m: emit({"ts": ts, "kind": "ssh_client", "client": m.group(1).strip(), "src": getattr(journal, "last_src", None)}); continue
            m = re.search(r"(Failed password|Invalid user (\S+)|Connection closed by authenticating user (\S+)|Accepted publickey for (\S+)|Connection from|Disconnected from).*?(\d+\.\d+\.\d+\.\d+)", msg)
            if m:
                emit({"ts": ts, "kind": "ssh", "src": m.group(5), "user": m.group(2) or m.group(3) or m.group(4), "result": "accepted" if "Accepted" in msg else "attempt"})
                continue
            m = re.search(r"Invalid user (\S+) from (\d+\.\d+\.\d+\.\d+)", msg)
            if m: emit({"ts": ts, "kind": "ssh", "src": m.group(2), "user": m.group(1), "result": "attempt"}); continue
    return last

def tail_file(path, state, key, parser):
    try: size = os.path.getsize(path)
    except Exception: return
    off = state.get(key, 0)
    if off > size: off = 0
    with open(path, "r", errors="replace") as f:
        f.seek(off)
        for line in f: parser(line)
        state[key] = f.tell()

def canary_parse(line):
    try:
        j = json.loads(line); j["kind"] = "canary"; emit(j)
    except Exception: pass

DNS_RE = re.compile(r"(\w{3} \d+ \d+:\d+:\d+) dnsmasq\[\d+\]: query\[(\w+)\] (\S+) from (\S+)")
DNS_REPLY = re.compile(r"reply (\S+) is (\S+)")
def _log_ts(prefix):
    # dnsmasq log prefix "Dec 11 23:38:36" (host local = UTC on CIOS hosts) -> epoch
    try:
        import calendar
        now = time.gmtime()
        t = time.strptime(f"{now.tm_year} {prefix}", "%Y %b %d %H:%M:%S")
        ep = calendar.timegm(t)
        if ep > time.time() + 86400: ep -= 365*86400
        return ep
    except Exception:
        return int(time.time())
def dns_parse_factory(state):
    def parse(line):
        m = DNS_RE.search(line)
        if m:
            emit({"ts": _log_ts(m.group(1)), "kind": "dns", "qtype": m.group(2), "qname": m.group(3), "src": m.group(4)})
        elif "NXDOMAIN" in line or "is NXDOMAIN" in line:
            mp = re.match(r"(\w{3} \d+ \d+:\d+:\d+)", line)
            emit({"ts": _log_ts(mp.group(1)) if mp else int(time.time()), "kind": "dns_nx", "line": line.strip()[-120:]})
    return parse

def conntrack_snapshot():
    flows = []
    try:
        for line in open("/proc/net/nf_conntrack"):
            parts = line.split()
            if len(parts) < 5: continue
            proto = parts[2] if parts[0] in ("ipv4", "ipv6") else parts[0]
            d = {}
            for p in parts:
                if "=" in p:
                    k, v = p.split("=", 1)
                    if k not in d: d[k] = v
            if "src" in d and "dst" in d:
                flows.append({"proto": proto, "src": d["src"], "dst": d["dst"], "sport": d.get("sport"), "dport": d.get("dport")})
    except Exception:
        pass
    emit({"ts": int(time.time()), "kind": "conntrack", "flows": flows[:2000]})

def wg_snapshot():
    try:
        out = subprocess.run(["wg", "show", "all", "latest-handshakes"], capture_output=True, text=True, timeout=10).stdout
        peers = {}
        for line in out.splitlines():
            p = line.split()
            if len(p) >= 3: peers[p[1]] = int(p[2])
        eps = subprocess.run(["wg", "show", "all", "endpoints"], capture_output=True, text=True, timeout=10).stdout
        ep = {}
        for line in eps.splitlines():
            p = line.split()
            if len(p) >= 3: ep[p[1]] = p[2]
        emit({"ts": int(time.time()), "kind": "wg", "peers": peers, "endpoints": ep})
    except Exception:
        pass

def main():
    state = load_state()
    cur = journal(state.get("cursor"))
    if cur and not os.environ.get("COLLECT_BACKFILL"): state["cursor"] = cur
    tail_file(CANARY_LOG, state, "canary_off", canary_parse)
    tail_file("/var/log/cios-arp.jsonl", state, "arp_off", canary_parse)
    tail_file("/var/log/cios-tcp.jsonl", state, "tcp_off", canary_parse)
    # suricata eve anomalies (kamatera)
    def eve_parse(line):
        try:
            j = json.loads(line)
            if j.get("event_type") in ("anomaly", "alert"):
                emit({"ts": int(time.time()), "kind": "tcp_anomaly", "src": j.get("src_ip"), "dst": j.get("dest_ip"), "dport": j.get("dest_port"), "anomaly": (j.get("anomaly") or j.get("alert") or {}).get("signature", "suricata-anomaly")})
        except Exception: pass
    tail_file("/var/log/suricata/eve.json", state, "eve_off", eve_parse)
    if os.path.exists(DNS_LOG): tail_file(DNS_LOG, state, "dns_off", dns_parse_factory(state))
    conntrack_snapshot()
    wg_snapshot()
    save_state(state)

if __name__ == "__main__":
    main()
