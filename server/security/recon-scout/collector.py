#!/usr/bin/env python3
"""SCOUT COMMANDO (MARINER) — codename DAFNA. Host collector (read-only).

Aggregates live CIOS telemetry into data.recon for the Recon scout program.
Every input is traceable to a log, counter, or state file named in
collector.json. Changes no firewall or system state. Stdlib only.

Sectors: PERIMETER, IDENTITY, PHONE, DECEPTION, EGRESS, POSTURE.
Window: last 24h for event feeds; nft counters cumulative (runner deltas
them via the previous patrol summary).
"""
import json, os, re, sqlite3, subprocess, sys, time, collections, datetime

BASE = "/root/cios/security/recon-scout"
STATE_DIR = "/root/cios/state/scout-commando"
ATTACKS = "/root/cios/out/security/attacks.jsonl"
ALERTS = "/root/cios/state/detect-alerts.jsonl"
BANHITS = "/root/cios/security/ban-hits.jsonl"
DB = "/root/cios/state/detect.db"
DNSLOG = "/var/log/cios-phone-dns.log"
AUTHLOG = "/var/log/auth.log"
TELEMETRY = "/root/cios/state/govban-telemetry.json"
BGP_BASE = "/root/cios/security/detect/bgp-baseline.json"
PHONE_PUB = "fE3JBe7Sie/2xDTQUw7DsmfUFOdfomC3zHgW+fQrY2Y="
HOST_IPS = {"77.216.221.30", "195.88.24.195", "18.225.180.43"}
CANARY_PORTS = {23, 2323, 2222, 3389, 5900, 8080, 8443, 9200, 27017, 443}
SCANNER_ASN = {398324, 398705, 394627, 399629, 209334}
SCANNER_RDNS = ("shodan", "censys", "shadowserver", "greynoise", "binaryedge",
                "stretchoid", "internet-census", "rapid7", "paloaltonetworks",
                "cortex", "modat", "scanner", "leakix", "onyphe", "criminalip",
                "fofa", "zoomeye")
NOW = int(time.time())
CUT = NOW - 86400
SOURCES = {}

def sh(cmd, timeout=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout
    except Exception:
        return ""

def ssh_ec2(cmd, timeout=60):
    return sh(["ssh", "-i", "/root/.ssh/cios-board-mirror", "-o", "BatchMode=yes",
               "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=accept-new",
               "ec2-user@10.8.0.2", cmd], timeout)

def parse_ts(s):
    try:
        return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception:
        try:
            return float(s)
        except Exception:
            return 0.0

def read_jsonl(path, cutoff=CUT):
    rows = []
    try:
        for line in open(path):
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if parse_ts(r.get("ts", 0)) >= cutoff:
                rows.append(r)
    except Exception:
        pass
    return rows

# ---------------- nft: set sizes + drop counters ----------------
def nft_facts(table_json_text):
    sets, drops = {}, {}
    phone_drops = {"nondns": 0, "mesh": 0}
    try:
        d = json.loads(table_json_text)
    except Exception:
        return sets, drops, phone_drops
    for o in d.get("nftables", []):
        s = o.get("set")
        if s:
            sets[s["name"]] = len(s.get("elem", []))
        r = o.get("rule")
        if not r:
            continue
        expr = r.get("expr", [])
        has_drop = any("drop" in e for e in expr)
        counter = next((e["counter"]["packets"] for e in expr if "counter" in e), 0)
        for e in expr:
            m = e.get("match")
            if not m:
                continue
            right = m.get("right")
            if isinstance(right, str) and right.startswith("@") and has_drop:
                key = f"{r.get('chain','?')}:{right[1:]}"
                drops[key] = drops.get(key, 0) + counter
            if right == "10.8.0.10" and has_drop:
                phone_drops["nondns"] += counter
    return sets, drops, phone_drops

local_nft = sh(["nft", "-j", "list", "table", "inet", "cios_govban"], 30)
c_sets, c_drops, c_phone_drops = nft_facts(local_nft)
SOURCES["nft_contabo"] = "nft -j list table inet cios_govban (local)"
conduct_txt = sh(["nft", "-j", "list", "set", "inet", "cios_conduct", "conduct_ban"], 30)
conduct_n = 0
try:
    for o in json.loads(conduct_txt).get("nftables", []):
        if o.get("set"):
            conduct_n = len(o["set"].get("elem", []))
except Exception:
    pass

ec2_nft = ssh_ec2("sudo -n nft -j list table inet cios_govban 2>/dev/null", 40)
e_sets, e_drops, _ = nft_facts(ec2_nft)
ec2_ok = bool(e_sets)
SOURCES["nft_ec2"] = "ssh ec2-user@10.8.0.2 (cios-board-mirror key) sudo nft -j list table inet cios_govban"

kam_txt = ssh_ec2("ssh -i ~/.ssh/id_ubuntu_watchdog -o BatchMode=yes -o ConnectTimeout=6 -o StrictHostKeyChecking=accept-new -o IdentitiesOnly=yes root@10.8.0.4 hostname 2>/dev/null", 25)
kam_ok = "cios-worker" in kam_txt.lower() or "kamatera" in kam_txt.lower()
SOURCES["kamatera_probe"] = "Contabo->EC2 (board-mirror) -> Kamatera root@10.8.0.4 (EC2 watchdog key) hostname"

def drop_total(drops, chain_part=None):
    return sum(v for k, v in drops.items() if chain_part is None or k.startswith(chain_part))

govban_in_drops = sum(v for k, v in c_drops.items() if k.startswith("gov_input"))
govban_fwd_drops = sum(v for k, v in c_drops.items() if k.startswith("gov_forward") or "forward" in k)

# ---------------- PERIMETER feeds ----------------
attacks = read_jsonl(ATTACKS)
SOURCES["attacks"] = ATTACKS + " (ufw blocked events, 24h)"
atk_agg = {}
port_counter = collections.Counter()
def is_baseline_src(ip):
    if ip in HOST_IPS or ip.startswith("10.8.0.") or ip.startswith("87.81."):
        return True
    if ip.startswith(("127.", "192.168.", "172.16.", "172.17.", "172.18.", "172.19.",
                      "172.20.", "172.21.", "172.22.", "172.23.", "172.24.", "172.25.",
                      "172.26.", "172.27.", "172.28.", "172.29.", "172.30.", "172.31.")):
        return True
    return False

baseline_excluded = 0
for r in attacks:
    ip = r.get("ip")
    if not ip:
        continue
    if is_baseline_src(ip):
        baseline_excluded += 1
        continue
    a = atk_agg.setdefault(ip, {"attempts": 0, "ports": set(), "ssh": 0, "bait": 0})
    a["attempts"] += int(r.get("packets", 1) or 1)
    for p in (r.get("ports") or []):
        try:
            p = int(p)
        except Exception:
            continue
        a["ports"].add(p)
        port_counter[p] += 1
        if p == 22:
            a["ssh"] += 1
        if p in CANARY_PORTS:
            a["bait"] += 1

banhits = read_jsonl(BANHITS)
SOURCES["banhits"] = BANHITS + " (24h)"
ban_in, ban_out = collections.Counter(), 0
ban_tier = collections.Counter()
ban_src_tier = {}
self_probes = 0
TEST_NETS = ("198.51.100.", "192.0.2.", "203.0.113.")
for r in banhits:
    if r.get("dir") == "IN" and r.get("src"):
        if str(r.get("dst", "")).startswith(TEST_NETS):
            self_probes += 1  # our own govban verification probes (TEST-NET dst)
            continue
        ban_in[r["src"]] += 1
        ban_tier[str(r.get("tier"))] += 1
        ban_src_tier[r["src"]] = str(r.get("tier"))
    elif r.get("dir") == "OUT":
        ban_out += 1

ec2_ban_txt = ssh_ec2("sudo -n tail -n 400 /etc/cios-govban/ban-hits.jsonl 2>/dev/null", 40)
ec2_ban_in = 0
for line in ec2_ban_txt.splitlines():
    try:
        r = json.loads(line)
    except Exception:
        continue
    if parse_ts(r.get("ts", 0)) >= CUT and r.get("dir") == "IN" and not str(r.get("dst", "")).startswith(TEST_NETS):
        ec2_ban_in += 1
SOURCES["banhits_ec2"] = "ec2:/etc/cios-govban/ban-hits.jsonl tail 400 (24h IN count)"

alerts = read_jsonl(ALERTS)
SOURCES["alerts"] = ALERTS + " (24h)"
alert_classes = collections.Counter(r.get("class", "?") for r in alerts)
campaign_keys = sorted({r.get("key", "") for r in alerts if r.get("class") == "campaign"})
new_campaign_keys = sorted({r.get("key", "") for r in alerts
                            if r.get("class") == "campaign" and r.get("first_sighting")})

# ---------------- IDENTITY ----------------
def auth_stats(text):
    failed = len(re.findall(r"Failed password", text))
    invalid = len(re.findall(r"Invalid user", text))
    srcs = collections.Counter(re.findall(r"Failed password.*?from (\d+\.\d+\.\d+\.\d+)", text))
    srcs.update(re.findall(r"Invalid user .*? from (\d+\.\d+\.\d+\.\d+)", text))
    return failed, invalid, srcs

auth_txt = ""
try:
    auth_txt = open(AUTHLOG).read()
except Exception:
    pass
cur_year = datetime.datetime.now().year
auth_lines = []
for line in auth_txt.splitlines():
    m = re.match(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", line)
    if m:
        if parse_ts(m.group(1)) >= CUT:
            auth_lines.append(line)
        continue
    m = re.match(r"(\w{3})\s+(\d+)\s+(\d+):(\d+):(\d+)", line)
    if m:
        try:
            dt = datetime.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}:{m.group(4)}:{m.group(5)} {cur_year}",
                                            "%b %d %H:%M:%S %Y")
            if dt.timestamp() >= CUT:
                auth_lines.append(line)
        except Exception:
            pass
c_failed, c_invalid, c_auth_srcs = auth_stats("\n".join(auth_lines))
SOURCES["auth_contabo"] = AUTHLOG + " (24h ISO/syslog parse, sshd mesh-only)"

ec2_auth_txt = ssh_ec2("sudo -n journalctl -u sshd --since '24 hours ago' --no-pager 2>/dev/null | grep -E 'Failed password|Invalid user' | tail -n 3000", 60)
if not ec2_auth_txt.strip():
    ec2_auth_txt = ssh_ec2("sudo -n grep -hE 'Failed password|Invalid user' /var/log/secure /var/log/auth.log 2>/dev/null | tail -n 3000", 40)
e_failed, e_invalid, e_auth_srcs = auth_stats(ec2_auth_txt)
SOURCES["auth_ec2"] = "ec2 journalctl -u sshd 24h Failed/Invalid (fallback /var/log/secure)"

def f2b(text):
    banned = re.search(r"Currently banned:\s*(\d+)", text)
    total = re.search(r"Total banned:\s*(\d+)", text)
    return (int(banned.group(1)) if banned else -1, int(total.group(1)) if total else -1)

c_f2b = f2b(sh(["fail2ban-client", "status", "sshd"], 20))
e_f2b = f2b(ssh_ec2("sudo -n fail2ban-client status sshd 2>/dev/null", 30))
SOURCES["fail2ban"] = "fail2ban-client status sshd (both hosts)"

sshd_pw = sh(["sshd", "-T"], 15)
password_auth = "passwordauthentication yes" in sshd_pw.lower()
SOURCES["sshd_T"] = "sshd -T (Contabo)"

# conntrack: WG probes + egress snapshot
wg_probe_srcs = collections.Counter()
egress_dst = collections.Counter()
egress_ports = collections.Counter()
direct_ip_dst = collections.Counter()
enrich = {}
try:
    c = sqlite3.connect(DB)
    for ip, asn, asname, rdns, org in c.execute("SELECT ip,asn,asname,rdns,org FROM enrich"):
        enrich[ip] = {"asn": asn or "", "asname": asname or "", "rdns": (rdns or "").lower(), "org": org or ""}
    fp_rows = c.execute("SELECT fp, ip, host, n FROM fp").fetchall()
    egress_base_n = c.execute("SELECT COUNT(*) FROM egress_base").fetchone()[0]
    nrd_n = c.execute("SELECT COUNT(*) FROM nrd").fetchone()[0]
except Exception:
    fp_rows, egress_base_n, nrd_n = [], -1, -1
SOURCES["detect_db"] = DB + " enrich/fp/egress_base/nrd (read-only)"

wg_peers_txt = sh(["wg", "show", "wg0", "endpoints"], 15)
baseline_srcs = set(HOST_IPS)
phone_ep = ""
for line in wg_peers_txt.splitlines():
    parts = line.split()
    if len(parts) == 2 and parts[1] != "(none)":
        baseline_srcs.add(parts[1].rsplit(":", 1)[0].strip("[]"))
        if parts[0] == PHONE_PUB:
            phone_ep = parts[1].rsplit(":", 1)[0].strip("[]")
conntrack_ok = os.path.exists("/proc/net/nf_conntrack")
if conntrack_ok:
    try:
        for line in open("/proc/net/nf_conntrack"):
            ms = re.search(r"src=(\d+\.\d+\.\d+\.\d+).*?dst=(\d+\.\d+\.\d+\.\d+).*?dport=(\d+)", line)
            if not ms:
                continue
            src, dst, dport = ms.group(1), ms.group(2), int(ms.group(3))
            if dport == 51820 and src not in baseline_srcs and not src.startswith("10.8.0."):
                wg_probe_srcs[src] += 1
            if src == "77.216.221.30" and dst not in HOST_IPS and not dst.startswith("10.8.0."):
                egress_dst[dst] += 1
                egress_ports[dport] += 1
                if not enrich.get(dst, {}).get("rdns"):
                    direct_ip_dst[dst] += 1
    except Exception:
        pass
SOURCES["conntrack"] = "/proc/net/nf_conntrack snapshot (WG probes, egress); absent on this kernel if conntrack_ok=false"

# WG probes via kernel journal (DETECT-UDP to 51820) — works without conntrack
jrn = sh(["journalctl", "--since", "-24h", "--no-pager", "-q", "-g", "DPT=51820"], 60)
for line in jrn.splitlines():
    ms = re.search(r"SRC=(\d+\.\d+\.\d+\.\d+)", line)
    if ms and ms.group(1) not in baseline_srcs and not ms.group(1).startswith("10.8.0."):
        wg_probe_srcs[ms.group(1)] += 1
SOURCES["wg_probes_journal"] = "journalctl -g DPT=51820 24h SRC extraction"

# Egress snapshot via ss (server-originated established flows)
ss_txt = sh(["ss", "-tnH", "state", "established"], 20)
for line in ss_txt.splitlines():
    p = line.split()
    if len(p) < 5:
        continue
    local, peer = p[3], p[4]
    laddr = local.rpartition(":")[0].strip("[]")
    paddr, _, pport = peer.rpartition(":")
    paddr = paddr.strip("[]")
    if laddr in ("77.216.221.30",) and paddr not in HOST_IPS and not paddr.startswith("10.8.0."):
        try:
            pp = int(pport)
        except Exception:
            continue
        egress_dst[paddr] += 1
        egress_ports[pp] += 1
        if not enrich.get(paddr, {}).get("rdns"):
            direct_ip_dst[paddr] += 1
SOURCES["egress_ss"] = "ss -tnH state established (server-originated egress snapshot)"

egress_asns = collections.Counter()
for dst in egress_dst:
    asn = enrich.get(dst, {}).get("asn", "")
    if asn:
        egress_asns[asn] += 1
egress_new_asn = [r.get("msg", "")[:90] for r in alerts if r.get("class") == "egress-new-asn"]

# ---------------- PHONE ----------------
hs_txt = sh(["wg", "show", "wg0", "latest-handshakes"], 15)
tr_txt = sh(["wg", "show", "wg0", "transfer"], 15)
phone_hs_age = -1
phone_rx = phone_tx = 0
wg_now = int(time.time())
for line in hs_txt.splitlines():
    p = line.split()
    if len(p) == 2 and p[0] == PHONE_PUB:
        phone_hs_age = max(0, wg_now - int(p[1]))
for line in tr_txt.splitlines():
    p = line.split()
    if len(p) == 3 and p[0] == PHONE_PUB:
        phone_rx, phone_tx = int(p[1]), int(p[2])
mesh_hs_max_age = -1
for line in hs_txt.splitlines():
    p = line.split()
    if len(p) == 2 and p[0] != PHONE_PUB:
        mesh_hs_max_age = max(mesh_hs_max_age, NOW - int(p[1]))
SOURCES["wg"] = "wg show wg0 latest-handshakes/transfer/endpoints"

phone_ep_asn = enrich.get(phone_ep, {}).get("asn", "")
if phone_ep and not phone_ep_asn:
    rev = ".".join(reversed(phone_ep.split(".")))
    out = sh(["dig", "+short", "TXT", f"{rev}.origin.asn.cymru.com"], 10)
    m = re.search(r'"(\d+) \|', out)
    if m:
        phone_ep_asn = m.group(1)
SOURCES["phone_ep_asn"] = "detect.db enrich cache, else Team Cymru DNS (public)"

dns_q = collections.Counter()
dns_total = dns_nx = sink_hits = gov_q = gov_nonsink = 0
sink_domains = {"ssa.gov", "usps.com"}
try:
    for line in open(DNSLOG):
        m = re.match(r"(\w{3})\s+(\d+)\s+(\d+):(\d+):(\d+)", line)
        if m:
            try:
                dt = datetime.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}:{m.group(4)}:{m.group(5)} {cur_year}",
                                                "%b %d %H:%M:%S %Y")
                if dt.timestamp() < CUT:
                    continue
            except Exception:
                pass
        qm = re.search(r"query\[\w+\]\s+(\S+)\s+from 10\.8\.0\.10", line)
        if qm:
            name = qm.group(1).lower().rstrip(".")
            dns_total += 1
            dns_q[name] += 1
            reg = ".".join(name.split(".")[-2:])
            if name.endswith((".gov", ".mil")):
                gov_q += 1
                if reg not in sink_domains:
                    gov_nonsink += 1
        if "is NXDOMAIN" in line:
            dns_nx += 1
        if re.search(r"config \S+ is (0\.0\.0\.0|::)", line):
            sink_hits += 1
except Exception:
    pass
SOURCES["phone_dns"] = DNSLOG + " (24h, queries from 10.8.0.10)"
rare_domains = sorted([d for d, n in dns_q.items() if n == 1])[:15]
top_domains = dns_q.most_common(8)
nx_rate_x1000 = int(1000 * dns_nx / dns_total) if dns_total else 0

# ---------------- DECEPTION ----------------
ec2_canary_txt = ssh_ec2("sudo -n cat /var/log/cios-canary.jsonl 2>/dev/null", 30)
canary_touches = []
canary_by_port = collections.Counter()
for line in ec2_canary_txt.splitlines():
    try:
        r = json.loads(line)
    except Exception:
        continue
    if r.get("event") == "canary-start" or r.get("src") in ("-", None):
        continue
    if int(r.get("ts", 0)) >= CUT:
        canary_touches.append(r)
        canary_by_port[int(r.get("dport", 0))] += 1
SOURCES["canary_ec2"] = "ec2:/var/log/cios-canary.jsonl (24h touches)"
canary_contabo = os.path.exists("/var/log/cios-canary.jsonl")
canary_token_alerts = alert_classes.get("canary-token", 0)
# Bait-port touches on Contabo surface as detect canary-touch alerts (nft DETECT
# logs); EC2 decoy log touches are the same event class on that host. Count both
# sources once each: alert-class touches (all hosts the classifier saw) plus
# EC2 log touches not already alerted are indistinguishable, so the scout uses
# max(alert touches, ec2 log touches) as the floor and reports both numbers.
canary_alert_touches = alert_classes.get("canary-touch", 0)
canary_touches24 = max(canary_alert_touches, len(canary_touches))
SOURCES["canary_alerts"] = ALERTS + " canary-touch class (24h)"
c2_scores = []
for r in alerts:
    if r.get("class") == "possible-c2":
        m = re.search(r"score=(\d+)", r.get("msg", ""))
        c2_scores.append(int(m.group(1)) if m else 0)
c2_max_score = max(c2_scores) if c2_scores else 0

# ---------------- POSTURE ----------------
def listeners(text):
    out = []
    for line in text.splitlines():
        p = line.split()
        if len(p) < 5:
            continue
        proto = p[0]
        local = p[4]
        if ":" not in local:
            continue
        addr, _, port = local.rpartition(":")
        addr = addr.strip("[]")
        try:
            port = int(port)
        except Exception:
            continue
        public = addr in ("0.0.0.0", "::", "*", "77.216.221.30", "18.225.180.43")
        out.append({"proto": proto, "addr": addr, "port": port, "public": public})
    return out

c_listeners = listeners(sh(["ss", "-tulnH"], 20))
e_listeners = listeners(ssh_ec2("ss -tulnH 2>/dev/null", 30))
SOURCES["listeners"] = "ss -tulnH (both hosts)"
EXPECTED_PUBLIC = {"contabo": {"udp:51820"},
                   "ec2": {"tcp:22", "udp:51820"} | {f"tcp:{p}" for p in sorted(CANARY_PORTS)}}  # EC2 canary decoys are expected surface

def drift(lst, host):
    got = {f"{l['proto']}:{l['port']}" for l in lst if l["public"]}
    return sorted(got - EXPECTED_PUBLIC[host]), sorted(EXPECTED_PUBLIC[host] - got)

c_drift, c_missing = drift(c_listeners, "contabo")
e_drift, e_missing = drift(e_listeners, "ec2")

services = ["cios-govban.service", "cios-detect.timer", "cios-govban-telemetry.timer",
            "cios-govban-refresh.timer", "dnsmasq.service", "fail2ban.service"]
svc_state = {}
for s in services:
    svc_state[s] = sh(["systemctl", "is-active", s], 15).strip() or "unknown"
SOURCES["services"] = "systemctl is-active " + ",".join(services)

def age_s(path):
    try:
        return NOW - int(os.path.getmtime(path))
    except Exception:
        return -1

telemetry_ages = {"govban_telemetry": age_s(TELEMETRY), "detect_alerts": age_s(ALERTS),
                  "ban_hits": age_s(BANHITS), "phone_dns": age_s(DNSLOG),
                  "attacks": age_s(ATTACKS), "bgp_baseline": age_s(BGP_BASE)}
SOURCES["telemetry_ages"] = "mtime ages of telemetry files"
_pull = {}
try: _pull = json.load(open("/root/cios/state/detect-pull-health.json"))
except Exception: pass
classifier_pull_ok = bool(_pull.get("ok")) and (time.time() - _pull.get("ts", 0) < 900)
SOURCES["classifier_pull"] = "detect-pull-health.json per-host pull counts (fresh<15min, ec2+kamatera>0): " + json.dumps(_pull.get("counts", {}))
bgp_alerts = alert_classes.get("bgp-spoof", 0)
spoof_alerts = sum(v for k, v in alert_classes.items() if "spoof" in k or k in ("wg-probe", "phone-anomaly"))

# fingerprint campaigns from detect.db
fp_by = collections.defaultdict(lambda: {"ips": set(), "hosts": set(), "n": 0})
for fp, ip, host, n in fp_rows:
    fp_by[fp]["ips"].add(ip)
    fp_by[fp]["hosts"].add(host)
    fp_by[fp]["n"] += int(n or 0)
fp_campaigns = [{"fp": k[:40], "ips": len(v["ips"]), "hosts": len(v["hosts"]), "n": v["n"]}
                for k, v in fp_by.items() if len(v["ips"]) >= 2 or len(v["hosts"]) >= 2]

# ---------------- CONTACTS (merged, enriched) ----------------
contacts = {}
def contact(ip):
    return contacts.setdefault(ip, {"ip": ip, "attempts": 0, "ports": set(), "ssh": 0,
                                    "canary": 0, "bait": 0, "govban": 0, "tier": "NONE", "feeds": set()})
for ip, a in atk_agg.items():
    c = contact(ip)
    c["attempts"] += a["attempts"]; c["ports"] |= a["ports"]; c["ssh"] += a["ssh"]
    c["bait"] += a["bait"]; c["feeds"].add("contabo")
for ip, n in ban_in.items():
    c = contact(ip)
    c["govban"] += n; c["tier"] = ban_src_tier.get(ip, "NONE"); c["feeds"].add("contabo")
for ip, n in e_auth_srcs.items():
    c = contact(ip)
    c["ssh"] += n; c["attempts"] += n; c["ports"].add(22); c["feeds"].add("ec2")
for r in canary_touches:
    src = r.get("src")
    if src:
        c = contact(src)
        c["canary"] += 1; c["attempts"] += 1; c["feeds"].add("ec2")
        if r.get("dport"):
            c["ports"].add(int(r["dport"]))
for r in alerts:
    if r.get("class") == "canary-touch":
        key = r.get("key", "")
        if key.startswith("canary-"):
            src = key[len("canary-"):]
            if re.match(r"\d+\.\d+\.\d+\.\d+$", src):
                c = contact(src)
                if c["canary"] == 0:
                    c["canary"] += 1; c["attempts"] += 1
                c["feeds"].add("contabo")

asn_groups = collections.Counter()
for ip in contacts:
    asn = enrich.get(ip, {}).get("asn", "")
    if asn:
        asn_groups[asn] += 1

contact_rows = []
for ip, c in contacts.items():
    en = enrich.get(ip, {})
    asn = en.get("asn", "")
    scanner = False
    try:
        scanner = int(asn) in SCANNER_ASN if asn else False
    except Exception:
        pass
    if any(s in en.get("rdns", "") for s in SCANNER_RDNS):
        scanner = True
    contact_rows.append({
        "ip": ip, "attempts": c["attempts"], "ports": len(c["ports"]), "ssh": c["ssh"],
        "canary": c["canary"], "bait": c["bait"], "govban": c["govban"], "tier": c["tier"],
        "scanner": scanner, "asn": asn or "0", "asn_group": asn_groups.get(asn, 0),
        "hosts": len(c["feeds"]), "asname": (en.get("asname") or "")[:28],
    })
contact_rows.sort(key=lambda r: (-(r["canary"] > 0), -(r["govban"] > 0), -r["attempts"], -r["ports"], r["ip"]))
contact_rows = contact_rows[:60]
SOURCES["contacts"] = "attacks+ban-hits+ec2-auth+ec2-canary merged, detect.db enrich"

# ---------------- PREV patrol ----------------
prev = {}
try:
    prev = json.load(open(f"{STATE_DIR}/latest-summary.json"))
except Exception:
    prev = {}
prev_levels = prev.get("levels", {}) if isinstance(prev, dict) else {}
prev_counters = prev.get("counters", {}) if isinstance(prev, dict) else {}

# ---------------- emit data.recon ----------------
def b(x):
    return "true" if x else "false"

def esc(s):
    return str(s).replace("\\", " ").replace('"', "'")[:60]

out = []
out.append("# generated by collector.py — SCOUT COMMANDO (MARINER) codename DAFNA, read-only telemetry")
out.append(f"let META = {{ts: {NOW}, window_h: 24, prev_present: {b(bool(prev))}}}")
out.append("let PERIM = {probes24: %d, probe_srcs: %d, govban_in24: %d, govban_out24: %d, ec2_govban_in24: %d, "
           "nft_in_drops: %d, nft_fwd_drops: %d, conduct_bans: %d, alert_scan24: %d, alert_unknown24: %d, "
           "campaigns24: %d, new_campaigns24: %d, fp_campaigns: %d, top_port: %d, top_port_n: %d}" % (
    len(attacks), len(atk_agg), sum(ban_in.values()), ban_out, ec2_ban_in,
    govban_in_drops, govban_fwd_drops, conduct_n,
    alert_classes.get("scan", 0), alert_classes.get("unknown-attempt", 0),
    len(campaign_keys), len(new_campaign_keys), len(fp_campaigns),
    port_counter.most_common(1)[0][0] if port_counter else 0,
    port_counter.most_common(1)[0][1] if port_counter else 0))
out.append("let IDENTITY = {auth_failed: %d, auth_invalid: %d, auth_srcs: %d, ec2_auth_failed: %d, ec2_auth_invalid: %d, "
           "ec2_auth_srcs: %d, f2b_banned: %d, f2b_total: %d, ec2_f2b_banned: %d, wg_probe_srcs: %d, wg_probe_flows: %d, "
           "wg_probe_alerts24: %d, password_auth: %s, spoof_alerts24: %d}" % (
    c_failed, c_invalid, len(c_auth_srcs), e_failed, e_invalid, len(e_auth_srcs),
    c_f2b[0], c_f2b[1], e_f2b[0], len(wg_probe_srcs), sum(wg_probe_srcs.values()),
    alert_classes.get("wg-probe", 0), b(password_auth), spoof_alerts))
out.append("let PHONE = {hs_age_s: %d, rx_mb: %d, tx_mb: %d, mesh_hs_max_age_s: %d, ep_asn: \"%s\", dns_total: %d, "
           "dns_nx: %d, nx_rate_x1000: %d, sink_hits: %d, gov_q: %d, gov_nonsink_q: %d, distinct_domains: %d, "
           "rare_domains: %d, c2_alerts24: %d, c2_max_score: %d, phone_nondns_drops: %d}" % (
    phone_hs_age, phone_rx // 1048576, phone_tx // 1048576, mesh_hs_max_age, esc(phone_ep_asn),
    dns_total, dns_nx, nx_rate_x1000, sink_hits, gov_q, gov_nonsink, len(dns_q),
    len([d for d, n in dns_q.items() if n == 1]), alert_classes.get("possible-c2", 0), c2_max_score,
    c_phone_drops["nondns"]))
out.append("let DECEP = {canary_touches24: %d, canary_ports_hit: %d, canary_token_alerts24: %d, canary_contabo: %s, "
           "canary_ec2: %s, canary_kamatera_known: %s}" % (
    canary_touches24, len(canary_by_port), canary_token_alerts,
    b(canary_contabo), b(ec2_ok), b(kam_ok)))
out.append("let EGRESS = {flows_dst: %d, asns_seen: %d, direct_ip_dst: %d, new_asn_alerts24: %d, baseline_asns: %d, "
           "nonstd_ports: %d, conntrack_ok: %s}" % (
    len(egress_dst), len(egress_asns), len(direct_ip_dst), len(egress_new_asn), egress_base_n,
    len([p for p in egress_ports if p not in (53, 80, 443, 22, 51820, 853)]), b(conntrack_ok)))
svc_down = sum(1 for v in svc_state.values() if v not in ("active",))
stale = sum(1 for v in telemetry_ages.values() if v > 7200 or v < 0)
out.append("let POSTURE = {c_tier1: %d, c_mil: %d, c_state: %d, c_tor: %d, c_vpn: %d, e_tier1: %d, e_mil: %d, e_state: %d, "
           "ec2_ok: %s, kamatera_ok: %s, drift: %d, missing_listeners: %d, svc_down: %d, stale_feeds: %d, "
           "classifier_pull_ok: %s, bgp_alerts24: %d, sets_match: %s}" % (
    c_sets.get("gov_tier1", 0), c_sets.get("gov_mil", 0), c_sets.get("gov_state", 0),
    c_sets.get("tor_exit", 0), c_sets.get("vpn_egress", 0),
    e_sets.get("gov_tier1", 0), e_sets.get("gov_mil", 0), e_sets.get("gov_state", 0),
    b(ec2_ok), b(kam_ok), len(c_drift) + len(e_drift), len(c_missing) + len(e_missing),
    svc_down, stale, b(classifier_pull_ok), bgp_alerts,
    b(c_sets.get("gov_tier1", -1) == e_sets.get("gov_tier1", -2) and c_sets.get("gov_mil", -1) == e_sets.get("gov_mil", -2))))
lvl_order = {"quiet": 0, "watch": 1, "contact": 2, "engaged": 3}
out.append("let PREV = {perim: %d, identity: %d, phone: %d, decep: %d, egress: %d, posture: %d, probes24: %d, "
           "canary_touches24: %d, contacts: %d}" % (
    lvl_order.get(prev_levels.get("PERIMETER", "quiet"), 0), lvl_order.get(prev_levels.get("IDENTITY", "quiet"), 0),
    lvl_order.get(prev_levels.get("PHONE", "quiet"), 0), lvl_order.get(prev_levels.get("DECEPTION", "quiet"), 0),
    lvl_order.get(prev_levels.get("EGRESS", "quiet"), 0), lvl_order.get(prev_levels.get("POSTURE", "quiet"), 0),
    int(prev_counters.get("probes24", 0)), int(prev_counters.get("canary_touches24", 0)),
    int(prev_counters.get("contacts", 0))))
out.append("let CONTACTS = [")
rows = []
for r in contact_rows:
    rows.append('  {ip: "%s", attempts: %d, ports: %d, ssh: %d, canary: %d, bait: %d, govban: %d, tier: "%s", scanner: %s, asn: "%s", asn_group: %d, hosts: %d, asname: "%s"}' % (
        r["ip"], r["attempts"], r["ports"], r["ssh"], r["canary"], r["bait"], r["govban"], esc(r["tier"]),
        b(r["scanner"]), esc(r["asn"]), r["asn_group"], r["hosts"], esc(r["asname"])))
out.append(",\n".join(rows))
out.append("]")
out.append("let DRIFT = [")
drows = [f'  {{host: "contabo", item: "{esc(x)}", kind: "unexpected"}}' for x in c_drift]
drows += [f'  {{host: "ec2", item: "{esc(x)}", kind: "unexpected"}}' for x in e_drift]
drows += [f'  {{host: "contabo", item: "{esc(x)}", kind: "missing"}}' for x in c_missing]
drows += [f'  {{host: "ec2", item: "{esc(x)}", kind: "missing"}}' for x in e_missing]
out.append(",\n".join(drows))
out.append("]")
out.append("let RARE = [")
out.append(",\n".join(f'  {{domain: "{esc(d)}"}}' for d in rare_domains))
out.append("]")

with open(f"{BASE}/data.recon", "w") as f:
    f.write("\n".join(out) + "\n")

detail = {
    "ts": NOW, "sources": SOURCES,
    "perim": {"probes24": len(attacks), "baseline_excluded": baseline_excluded, "self_probes": self_probes, "probe_srcs": len(atk_agg),
              "govban_in24": sum(ban_in.values()), "govban_out24": ban_out,
              "govban_tiers24": dict(ban_tier), "ec2_govban_in24": ec2_ban_in,
              "nft_drops_contabo": c_drops, "nft_drops_ec2": e_drops,
              "sets_contabo": c_sets, "sets_ec2": e_sets, "conduct_bans": conduct_n,
              "top_ports": port_counter.most_common(8),
              "alert_classes24": dict(alert_classes),
              "campaign_keys": campaign_keys, "new_campaign_keys": new_campaign_keys,
              "fp_campaigns": fp_campaigns},
    "identity": {"contabo": {"failed": c_failed, "invalid": c_invalid, "srcs": dict(c_auth_srcs.most_common(8))},
                 "ec2": {"failed": e_failed, "invalid": e_invalid, "srcs": dict(e_auth_srcs.most_common(8))},
                 "f2b_contabo": c_f2b, "f2b_ec2": e_f2b, "wg_probe_srcs": dict(wg_probe_srcs),
                 "password_auth_contabo": password_auth},
    "phone": {"hs_age_s": phone_hs_age, "rx": phone_rx, "tx": phone_tx, "endpoint_ip": phone_ep,
              "endpoint_asn": phone_ep_asn, "dns_total": dns_total, "dns_nx": dns_nx,
              "sink_hits": sink_hits, "gov_q": gov_q, "gov_nonsink_q": gov_nonsink,
              "top_domains": top_domains, "rare_domains": rare_domains},
    "deception": {"canary_touches24": canary_touches24, "alert_touches24": canary_alert_touches,
                  "ec2_log_touches24": len(canary_touches), "by_port": dict(canary_by_port),
                  "touches": canary_touches[:10], "canary_contabo": canary_contabo},
    "egress": {"dst_top": egress_dst.most_common(10), "asns": dict(egress_asns),
               "direct_ip_dst": direct_ip_dst.most_common(10),
               "new_asn_alerts": egress_new_asn, "baseline_asns": egress_base_n,
               "ports": dict(egress_ports), "conntrack_ok": conntrack_ok},
    "posture": {"listeners_contabo": c_listeners, "listeners_ec2": e_listeners,
                "drift_contabo": c_drift, "drift_ec2": e_drift,
                "missing_contabo": c_missing, "missing_ec2": e_missing,
                "services": svc_state, "telemetry_ages_s": telemetry_ages,
                "classifier_pull_ok": classifier_pull_ok, "ec2_ok": ec2_ok,
                "kamatera_ok": kam_ok, "bgp_alerts24": bgp_alerts},
    "contacts": contact_rows,
    "prev_present": bool(prev),
}
with open(f"{BASE}/collector.json", "w") as f:
    json.dump(detail, f, indent=1)
print(json.dumps({"ts": NOW, "contacts": len(contact_rows), "probes24": len(attacks),
                  "ec2_ok": ec2_ok, "kamatera_ok": kam_ok, "dns_total": dns_total}))
