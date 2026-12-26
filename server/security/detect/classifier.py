#!/usr/bin/env python3
"""CIOS invisible-entity classifier (Contabo). Pulls collector events from all hosts,
enriches, classifies, clusters fingerprints into campaigns, alerts, conduct-bans.
Layers: baseline/attempt classification, fingerprint campaigns, canary, phone analytics,
egress baseline. Stdlib only. Light: 5-min timer."""
import json, subprocess, re, os, sys, time, ipaddress, sqlite3, math, collections, urllib.request, shlex

SEC = "/root/cios/security"; DET = f"{SEC}/detect"
STATE = "/root/cios/state"; DB = f"{STATE}/detect.db"
ALERTS = f"{STATE}/detect-alerts.jsonl"
LOCALGOV_ALERTS = f"{STATE}/localgov-alerts.jsonl"  # integration point: parallel localgov watcher
HOSTS = {"contabo": None, "ec2": "ec2"}
HOST_IPS = {"77.216.221.30", "18.225.180.43", "172.31.35.184"}  # incl. EC2 private ens5 addr (own conntrack src)
MESH = ipaddress.ip_network("10.8.0.0/24")
HATCH = ipaddress.ip_network("87.81.0.0/16")
CANARY_PORTS = {23, 2323, 2222, 3389, 5900, 8080, 8443, 9200, 27017, 443}
NODE_PORTS = {32749, 23000, 23001}  # Kamatera P2P
KNOWN_SCANNERS_ASN = {398324: "Shodan", 398705: "Censys", 394627: "PaloAlto-Xpanse", 399629: "GreyNoise"}
KNOWN_SCANNERS_RDNS = ("shodan", "censys", "shadowserver", "greynoise", "binaryedge", "stretchoid", "internet-census", "rapid7", "paloaltonetworks", "cortex", "modat", "scanner", "censys", "leakix", "onyphe", "criminalip", "fofa", "zoomeye")
KNOWN_SCANNERS_ASN_EXTRA = {209334: "Modat", 14061: None}
CANARY_TOKENS = []
try: CANARY_TOKENS = [l.strip() for l in open(f"{DET}/canary-tokens.txt") if l.strip()]
except Exception: pass
TG = "/root/cios/bin/tg-notify"

def sh(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0 and cmd and cmd[0] == "ssh":
            try:
                with open(f"{STATE}/detect-pull-errors.log", "a") as f:
                    f.write(json.dumps({"ts": int(time.time()), "rc": r.returncode, "err": (r.stderr or "")[:200]}) + "\n")
            except Exception: pass
        return r.stdout
    except Exception: return ""

# Remote pull paths (existing on-host keys only; /home/hatch/.ssh/config does not exist on Contabo):
# Contabo -> EC2 via board-mirror key; Kamatera via EC2 jump using EC2's watchdog key.
SSH_EC2 = ["ssh", "-i", "/root/.ssh/cios-board-mirror", "-o", "BatchMode=yes",
           "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=accept-new",
           "ec2-user@10.8.0.2"]
def ssh(host, cmd, timeout=120):
    if host is None: return sh(["bash", "-c", cmd], timeout)
    if host == "ec2": return sh(SSH_EC2 + [cmd], timeout)
    return ""

def db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS enrich(ip TEXT PRIMARY KEY, asn TEXT, asname TEXT, rdns TEXT, org TEXT, ts INT)")
    c.execute("CREATE TABLE IF NOT EXISTS fp(fp TEXT, ip TEXT, host TEXT, first INT, last INT, n INT, PRIMARY KEY(fp,ip,host))")
    c.execute("CREATE TABLE IF NOT EXISTS alerted(key TEXT PRIMARY KEY, ts INT)")
    c.execute("CREATE TABLE IF NOT EXISTS dns_seen(ip TEXT, ts INT)")
    c.execute("CREATE TABLE IF NOT EXISTS egress_base(asn TEXT PRIMARY KEY, ts INT)")
    c.execute("CREATE TABLE IF NOT EXISTS nrd(domain TEXT PRIMARY KEY, age_days INT, ts INT)")
    return c

C = db()
def enrich(ip):
    r = C.execute("SELECT asn,asname,rdns,org,ts FROM enrich WHERE ip=?", (ip,)).fetchone()
    if r and time.time() - r[4] < 7*86400: return {"asn": r[0], "asname": r[1], "rdns": r[2], "org": r[3]}
    asn = asname = rdns = org = ""
    try:
        rev = ".".join(reversed(ip.split(".")))
        out = sh(["dig", "+short", "+time=3", "+tries=1", "TXT", f"{rev}.origin.asn.cymru.com"], 6)
        m = re.search(r'"(\d+) \| ([^|]+) \|', out)
        if m:
            asn = m.group(1)
            out2 = sh(["dig", "+short", "+time=3", "+tries=1", "TXT", f"AS{asn}.asn.cymru.com"], 6)
            m2 = re.search(r"\| ([^|]+)\"", out2)
            asname = m2.group(1).strip() if m2 else ""
        r = sh(["dig", "+short", "+time=3", "+tries=1", "-x", ip], 6).strip()
        rdns = r.splitlines()[0] if r else ""
    except Exception: pass
    if not asn:
        try:
            req = urllib.request.Request(f"https://rdap.org/ip/{ip}", headers={"User-Agent": "cios-detect/1.0"})
            j = json.loads(urllib.request.urlopen(req, timeout=4).read())
            org = j.get("name", "") or ""
            for e in j.get("entities", []):
                for v in e.get("vcardArray", [None, []])[1]:
                    if v and v[0] == "fn": org = v[3]
        except Exception: pass
    C.execute("INSERT OR REPLACE INTO enrich VALUES(?,?,?,?,?,?)", (ip, asn, asname, rdns, org, int(time.time())))
    C.commit()
    return {"asn": asn, "asname": asname, "rdns": rdns, "org": org}

def norm_ip(ip):
    # IPv4-mapped IPv6 forms (::ffff:a.b.c.d) from dual-stack logs/conntrack must
    # normalize to plain IPv4 or baseline/protect guards are bypassed.
    if isinstance(ip, str) and ip.lower().startswith("::ffff:"):
        v4 = ip[7:]
        try: ipaddress.IPv4Address(v4); return v4
        except Exception: pass
    return ip

def is_baseline(ip, dport=None, host=None):
    ip = norm_ip(ip)
    try: a = ipaddress.ip_address(ip)
    except Exception: return True
    if a in MESH or a in HATCH or ip in HOST_IPS: return True
    if str(a).startswith("10.8.0."): return True
    return False

def in_protect(ip):
    ip = norm_ip(ip)
    try: a = ipaddress.ip_address(ip)
    except Exception: return True
    for net in ["87.81.0.0/16", "104.29.192.0/20", "77.216.0.0/16", "10.8.0.0/24", "127.0.0.0/8", "172.31.0.0/16", "169.254.0.0/16", "104.16.0.0/12", "172.64.0.0/13", "149.154.160.0/20", "99.86.0.0/16", "140.82.112.0/20", "20.250.0.0/16"]:
        if a in ipaddress.ip_network(net): return True
    return False

IMMEDIATE_TG = {"canary-touch","canary-token","campaign","spoof-attempt","arp-spoof","tcp-spoof","possible-c2","bgp-spoof","phone-anomaly","wg-probe"}
DIGEST = []
def alert(key, cls, msg, force=False, tg=True):
    now = int(time.time())
    r = C.execute("SELECT ts FROM alerted WHERE key=?", (key,)).fetchone()
    first = not r or now - r[0] > 86400
    rec = {"ts": now, "class": cls, "key": key, "msg": msg, "first_sighting": bool(first)}
    with open(ALERTS, "a") as f: f.write(json.dumps(rec) + "\n")
    if first:
        C.execute("INSERT OR REPLACE INTO alerted VALUES(?,?)", (key, now)); C.commit()
        if cls not in IMMEDIATE_TG:
            DIGEST.append((cls, msg)); return first
        if not tg: return first
        args = [TG, "--kind", "alert", "--dedupe", f"detect-{key}"]
        if force: args.append("--force")
        args.append(f"[DETECT:{cls}] {msg}")
        sh(args, 30)
    return first

def conduct_ban(ip, reason):
    ip = norm_ip(ip)
    if os.environ.get("DETECT_NOBAN"): return False
    if in_protect(ip) or is_baseline(ip): return False
    ok = True
    for hname, h in HOSTS.items():
        r = ssh(h, f"sudo nft add element inet cios_conduct conduct_ban '{{ {ip} timeout 7d }}' 2>&1", 30)
    alert(f"ban-{ip}", "conduct-ban", f"{ip} conduct-banned 7d on all hosts: {reason}")
    return ok

def collect():
    events = []
    counts = {}
    for hname, h in HOSTS.items():
        env = "COLLECT_BACKFILL='7 days ago' " if "--backfill" in sys.argv else ""
        out = ssh(h, f"sudo env {env}python3 /root/cios/security/detect/collector.py " + hname, 600)
        n = 0
        for line in out.splitlines():
            try:
                ev = json.loads(line)
                if ev.get("dport") is not None: ev["dport"] = str(ev["dport"])  # suricata emits int ports; nft emits str
                for _k in ("src", "dst"):
                    _v = ev.get(_k)
                    if isinstance(_v, str) and _v.startswith("::ffff:"): ev[_k] = _v[7:]  # normalize v4-mapped canary srcs
                for _k in ("src", "dst"):
                    if ev.get(_k): ev[_k] = norm_ip(ev[_k])
                for _fl in ev.get("flows", []) or []:
                    for _k in ("src", "dst"):
                        if _fl.get(_k): _fl[_k] = norm_ip(_fl[_k])
                events.append(ev); n += 1
            except Exception: pass
        counts[hname] = n
    try:
        json.dump({"ts": int(time.time()), "counts": counts,
                   "ok": counts.get("ec2", 0) > 0 and counts.get("contabo", 0) > 0},
                  open(f"{STATE}/detect-pull-health.json", "w"))
    except Exception: pass
    return events

def entropy(s):
    if not s: return 0
    c = collections.Counter(s); n = len(s)
    return -sum((v/n) * math.log2(v/n) for v in c.values())

def dga_score(domain):
    label = domain.split(".")[0]
    if len(label) < 10: return 0
    e = entropy(label)
    digits = sum(ch.isdigit() for ch in label) / len(label)
    vowels = sum(ch in "aeiou" for ch in label.lower()) / len(label)
    score = 0
    if e > 3.6: score += 2
    if digits > 0.25: score += 1
    if vowels < 0.2: score += 1
    if len(label) > 16: score += 1
    return score

def domain_age(domain):
    r = C.execute("SELECT age_days,ts FROM nrd WHERE domain=?", (domain,)).fetchone()
    if r and time.time() - r[1] < 7*86400: return r[0]
    age = -1
    try:
        req = urllib.request.Request(f"https://rdap.org/domain/{domain}", headers={"User-Agent": "cios-detect/1.0"})
        j = json.loads(urllib.request.urlopen(req, timeout=10).read())
        for ev in j.get("events", []):
            if ev.get("eventAction") == "registration":
                d = ev["eventDate"][:10]
                age = int((time.time() - time.mktime(time.strptime(d, "%Y-%m-%d"))) / 86400)
    except Exception: pass
    C.execute("INSERT OR REPLACE INTO nrd VALUES(?,?,?)", (domain, age, int(time.time()))); C.commit()
    return age

def main():
    backfill = "--backfill" in sys.argv
    events = collect()
    now = int(time.time())
    by_src = collections.defaultdict(list)
    dns_events = []
    wg_peers = {}
    for ev in events:
        if ev.get("kind") == "wg": wg_peers[ev.get("host")] = ev
        if ev.get("kind") == "dns": dns_events.append(ev)
        src = ev.get("src")
        if src and ev.get("kind") in ("nft", "ssh", "canary"): by_src[src].append(ev)
    # --- attempt classification ---
    for src, evs in by_src.items():
        if is_baseline(src): continue
        # admin SSH sessions from protected nets (e.g. Hatch egress) are baseline, not probes
        _ports = {e.get("dport") for e in evs if e.get("dport")}
        if in_protect(src) and _ports <= {"22"} and any(e.get("result") == "accepted" for e in evs):
            continue
        en = enrich(src)
        ports = {e.get("dport") for e in evs if e.get("dport")}
        hosts_hit = {e.get("host") for e in evs}
        canary = any(e.get("kind") == "canary" or (e.get("dport") and int(e["dport"]) in CANARY_PORTS and e.get("host") == "contabo") for e in evs)
        sshn = sum(1 for e in evs if e.get("kind") == "ssh")
        scanner = None
        if en["asn"] and int(en["asn"]) in KNOWN_SCANNERS_ASN: scanner = KNOWN_SCANNERS_ASN[int(en["asn"])]
        if en["asn"] and int(en["asn"]) in KNOWN_SCANNERS_ASN_EXTRA and KNOWN_SCANNERS_ASN_EXTRA[int(en["asn"])]: scanner = KNOWN_SCANNERS_ASN_EXTRA[int(en["asn"])]
        if any(s in (en["rdns"] or "").lower() for s in KNOWN_SCANNERS_RDNS): scanner = scanner or "known-scanner-rdns"
        # canary credential/token use
        token_hit = any(any(t in json.dumps(e) for t in CANARY_TOKENS) for e in evs) if CANARY_TOKENS else False
        if token_hit:
            alert(f"canary-token-{src}", "canary-token", f"CANARY CREDENTIAL USED from {src} ({en}) hosts={hosts_hit}", force=True)
            conduct_ban(src, "canary credential use"); continue
        if canary:
            alert(f"canary-{src}", "canary-touch", f"Canary touched by {src} ({en}) ports={sorted(p for p in ports if p)} hosts={hosts_hit}", force=True)
            conduct_ban(src, "canary touch"); continue
        if in_protect(src): continue  # protected nets (Hatch egress, deps): canary/token above still alert; scan/auth/unknown noise suppressed, never bannable
        if len(ports) >= 5 or len(hosts_hit) >= 2:
            cls = "scan"
            alert(f"scan-{src}", cls, f"Scan from {src} ({en}) ports={sorted(p for p in ports if p)} hosts={hosts_hit} scanner={scanner}")
            conduct_ban(src, f"scan {len(ports)} ports"); continue
        if sshn >= 3:
            alert(f"authprobe-{src}", "auth-probe", f"SSH auth probe from {src} ({en}) attempts={sshn}")
            conduct_ban(src, "ssh auth probe"); continue
        if scanner:
            alert(f"scanner-{src}", "known-scanner", f"{scanner} scan from {src} ({en}) ports={sorted(p for p in ports if p)}")
            conduct_ban(src, f"known scanner {scanner}"); continue
        alert(f"unknown-{src}", "unknown-attempt", f"Non-baseline attempt from {src} ({en}) ports={sorted(p for p in ports if p)} hosts={hosts_hit}", tg=False)
    # spoof events
    for ev in events:
        if ev.get("kind") == "nft" and str(ev.get("tag","")).startswith("SPOOF-"):
            src = ev.get("src","")
            if src and not is_baseline(src):
                alert(f"spoof-{ev['tag']}-{src}", "spoof-attempt", f"{ev['tag']} from {src} on {ev.get('host')} dport={ev.get('dport')} ({enrich(src)})", force=True)
                conduct_ban(src, f"spoof {ev['tag']}")
        if ev.get("kind") == "arp" and "changed ethernet" in str(ev.get("line","")):
            alert(f"arp-{ev.get('host')}", "arp-spoof", f"ARP binding change on {ev.get('host')}: {ev.get('line')}", force=True)
        if ev.get("kind") == "tcp_anomaly" and ev.get("anomaly") in ("rst-ttl-shift",) :
            alert(f"tcpspoof-{ev.get('src')}", "tcp-spoof", f"TCP RST TTL-shift spoof indicator {ev.get('src')} -> {ev.get('dst')}:{ev.get('dport')} syn_ttl={ev.get('syn_ttl')} rst_ttl={ev.get('rst_ttl')}", force=True)
            if ev.get("src"): conduct_ban(ev["src"], "tcp rst ttl-shift")
        if ev.get("kind") == "tcp_anomaly" and "suricata" in str(ev.get("anomaly","")).lower() or (ev.get("kind")=="tcp_anomaly" and ev.get("anomaly") not in ("rst","rst-ttl-shift",None)):
            alert(f"tcpspoof-suri-{ev.get('src')}", "tcp-spoof", f"Suricata anomaly {ev.get('anomaly')} {ev.get('src')} -> {ev.get('dst')}:{ev.get('dport')}")
    # --- fingerprints & campaigns ---
    fps = collections.defaultdict(set)
    for ev in events:
        ev_fps = []
        if ev.get("kind") == "ssh_client": ev_fps.append(f"ssh:{ev.get('client','')[:60]}")
        if ev.get("kind") == "canary" and ev.get("ja3"): ev_fps.append(f"ja3:{ev['ja3']}")
        if ev.get("kind") == "canary" and ev.get("ssh_client"): ev_fps.append(f"ssh:{ev['ssh_client'][:60]}")
        if ev.get("kind") == "canary" and ev.get("tcp_fp"): ev_fps.append(f"tcp:{ev['tcp_fp']}")
        for fp in ev_fps:
            if ev.get("src"):
                C.execute("INSERT INTO fp VALUES(?,?,?,?,?,1) ON CONFLICT(fp,ip,host) DO UPDATE SET last=?, n=n+1", (fp, ev["src"], ev.get("host"), now, now, now))
                fps[fp].add((ev["src"], ev.get("host")))
    C.commit()
    for fp, pairs in fps.items():
        ips = {p[0] for p in pairs}; hs = {p[1] for p in pairs}
        if len(hs) >= 2 or len(ips) >= 3:
            alert(f"campaign-{fp}", "campaign", f"Fingerprint campaign {fp}: IPs={sorted(ips)} hosts={sorted(hs)}", force=True)
            for ip in ips: conduct_ban(ip, f"campaign {fp}")
    # ASN-level scanner campaigns
    by_asn = collections.defaultdict(set)
    for src in by_src:
        if is_baseline(src) or in_protect(src): continue  # protected nets (Hatch egress etc.) never campaign sources
        en = enrich(src)
        if en["asn"]: by_asn[en["asn"]].add(src)
    for asn, ips in by_asn.items():
        if len(ips) >= 3:
            alert(f"asncampaign-{asn}", "campaign", f"ASN campaign AS{asn}: {len(ips)} IPs {sorted(ips)[:8]}", force=True)
            for ip in ips: conduct_ban(ip, f"ASN campaign {asn}")
    # WG probe detection: udp 51820 flows with no handshake
    wg_ok = set()
    for hname, wev in wg_peers.items():
        for pk, ep in (wev.get("endpoints") or {}).items():
            if ep and ep != "(none)": wg_ok.add(ep.rsplit(":",1)[0].strip("[]"))
    wg_probe_srcs = collections.Counter()
    for ev in events:
        if ev.get("kind") == "conntrack":
            for fl in ev.get("flows", []):
                if fl.get("dport") == "51820" and fl.get("src") not in wg_ok and not is_baseline(fl.get("src","")):
                    wg_probe_srcs[fl["src"]] += 1
    for src, n in wg_probe_srcs.items():
        if n >= 2:
            alert(f"wgprobe-{src}", "wg-probe", f"WireGuard probe source {src}: {n} flows, no handshake ({enrich(src)})")
    if len(wg_probe_srcs) >= 5:
        alert("wgprobe-burst", "wg-probe", f"WireGuard probe burst: {len(wg_probe_srcs)} sources no handshake", force=True)
    # Phone endpoint anomaly
    for hname, wev in wg_peers.items():
        for pk, ep in (wev.get("endpoints") or {}).items():
            if pk.startswith("fE3J") and ep and ep != "(none)":
                eip = ep.rsplit(":",1)[0].strip("[]")
                en = enrich(eip)
                prev = C.execute("SELECT asn,asname,rdns,org,ts FROM enrich WHERE ip=?", (eip,)).fetchone()
                C.execute("CREATE TABLE IF NOT EXISTS phone_ep(ip TEXT, asn TEXT, ts INT)")
                last = C.execute("SELECT ip,asn,ts FROM phone_ep ORDER BY ts DESC LIMIT 1").fetchone()
                if not last or last[0] != eip:
                    C.execute("INSERT INTO phone_ep VALUES(?,?,?)", (eip, en["asn"], now)); C.commit()
                    if last and now - last[2] < 7200 and en["asn"] and last[1] and en["asn"] != last[1]:
                        alert("phone-ep-jump", "phone-anomaly", f"Phone endpoint changed {last[0]}(AS{last[1]}) -> {eip}(AS{en['asn']} {en['asname']}) within 2h", force=True)
    # --- phone analytics ---
    q_by_domain = collections.defaultdict(list)
    nx = 0
    for ev in dns_events:
        q_by_domain[ev.get("qname", "")].append(ev.get("ts", now))
    for ev in events:
        if ev.get("kind") == "dns_nx": nx += 1
    if nx >= 20: alert("phone-nxburst", "possible-c2", f"Phone NXDOMAIN burst: {nx} in window")
    for dom, tss in q_by_domain.items():
        if not dom or dom.endswith((".local", ".lan")): continue
        sc = dga_score(dom)
        CDN_OK = ("gvt1.com","googlevideo.com","googleapis.com","gstatic.com","akamai.net","akamaiedge.net","cloudfront.net","fbcdn.net","cdninstagram.com","apple.com","icloud.com","microsoft.com","windowsupdate.com","mozilla.org","cloudflare.com","fastly.net","ytimg.com","ggpht.com","whatsapp.net","telegram.org","signal.org")
        if sc >= 3 and not dom.endswith(CDN_OK):
            reg = ".".join(dom.split(".")[-2:])
            age = domain_age(reg)
            if sc >= 4 or (0 <= age < 30):
                alert(f"dga-{dom}", "possible-c2", f"Phone DGA-like query {dom} score={sc} age_days={age}", force=(0 <= age < 30))
        if len(tss) >= 6:
            iv = sorted(tss); diffs = [iv[i+1]-iv[i] for i in range(len(iv)-1) if iv[i+1]-iv[i] > 0]
            if len(diffs) >= 5:
                mean = sum(diffs)/len(diffs)
                if mean > 0:
                    var = sum((d-mean)**2 for d in diffs)/len(diffs)
                    if math.sqrt(var)/mean < 0.25 and mean < 3600:
                        alert(f"beacon-{dom}", "possible-c2", f"Phone beaconing pattern {dom}: {len(tss)} queries interval~{int(mean)}s")
    DOH_IPS = {"8.8.8.8","8.8.4.4","1.1.1.1","1.0.0.1","9.9.9.9","149.112.112.112","94.140.14.14","94.140.15.15","208.67.222.222","208.67.220.220"}
    for ev in events:
        if ev.get("kind") == "conntrack":
            for fl in ev.get("flows", []):
                if fl.get("src") == "10.8.0.10" and fl.get("dst") in DOH_IPS and fl.get("dport") in ("443","853"):
                    alert(f"doh-{fl['dst']}", "doh-bypass", f"Phone flow to DoH endpoint {fl['dst']}:{fl['dport']} (DNS bypass attempt, info)", tg=False)
    # --- egress baseline ---
    known_asns = {r[0] for r in C.execute("SELECT asn FROM egress_base")}
    dns_ips = set()
    for ev in events:
        if ev.get("kind") == "conntrack":
            host = ev.get("host")
            for fl in ev.get("flows", []):
                src, dst = fl.get("src", ""), fl.get("dst", "")
                if src in HOST_IPS and dst not in HOST_IPS and not dst.startswith("10.8.0."):
                    en = enrich(dst)
                    dport = fl.get("dport")
                    if dport and int(dport) in NODE_PORTS: continue
                    if en["asn"] and en["asn"] not in known_asns:
                        alert(f"egress-{host}-{en['asn']}", "egress-new-asn", f"{host} egress to new ASN {en['asn']} {en['asname']} dst={dst}:{dport}")
                        C.execute("INSERT OR IGNORE INTO egress_base VALUES(?,?)", (en["asn"], now))
    C.commit()
    if DIGEST:
        import collections as _c
        counts = _c.Counter(cls for cls, _ in DIGEST)
        hour = time.strftime("%Y%m%d%H", time.gmtime(now))
        samples = "; ".join(m[:90] for _, m in DIGEST[:3])
        sh([TG, "--kind", "alert", "--dedupe", f"detect-digest-{hour}", f"[DETECT:digest] {dict(counts)} new: {samples}"], 30)
    print(json.dumps({"events": len(events), "sources": len(by_src), "dns": len(dns_events), "ts": now, "digest": len(DIGEST), "hosts": sorted({e.get("host") for e in events if e.get("host")})}))

if __name__ == "__main__":
    main()
