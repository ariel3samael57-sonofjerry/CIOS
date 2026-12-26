#!/usr/bin/env python3
"""Local-government attempt watcher.

Central mode (Contabo, --central): classify own phone DNS + kernel journal
(GOVBAN-STATE hits, UFW/firewalld drops enriched via rDNS/RDAP) + sshd attempts;
merge edge events from STATE_DIR/localgov-incoming/*-events.jsonl; alert via
tg-notify on first sighting per entity per day; append events to
STATE_DIR/localgov-alerts.jsonl; write localgov-alerts-summary.json.

Edge mode (EC2/Kamatera): classify local logs, append events to local file,
scp to Contabo mesh incoming dir using $SHIP_KEY.

Env: STATE_DIR (default /root/cios/state), SEC_DIR (default /root/cios/security),
     SHIP_KEY, SHIP_DEST (default root@10.8.0.1), HOST_TAG.
"""
import json, re, os, sys, socket, subprocess, urllib.request, urllib.parse
from datetime import datetime, timezone

STATE_DIR = os.environ.get("STATE_DIR", "/root/cios/state")
SEC_DIR = os.environ.get("SEC_DIR", "/root/cios/security")
HOST_TAG = os.environ.get("HOST_TAG", socket.gethostname())
CENTRAL = "--central" in sys.argv
os.makedirs(STATE_DIR, exist_ok=True)
os.makedirs(f"{STATE_DIR}/localgov-incoming", exist_ok=True)
STATE_F = f"{STATE_DIR}/localgov-watch-state.json"
EVENTS_F = f"{STATE_DIR}/localgov-alerts.jsonl" if CENTRAL else f"{STATE_DIR}/localgov-edge-events.jsonl"

PROBATION_RE = re.compile(r"(?ix)probation|parole|pretrial|community corrections")
LOCAL_RE = re.compile(r"(?ix)county|city of|town of|village|borough|township|parish|sheriff|court|district attorney|housing authority|transit|school district|public schools|board of education|police|fire department|fire district|port authority|water authority|sewer|juvenile|public defender|election|municipal|probate|clerk|assessor|emergency management|transportation authority|airport authority|school board|health department|human services|child welfare|public works|detention|jail|state police|highway patrol|attorney general|secretary of state|legislature|general assembly|supreme court|administrative office|motor vehicles|department of|office of the|board of|commission|authority|district|province|ministry|government|public safety|conseil scolaire|regional municipality|regional district|state of|commonwealth|corrections|us courts")
EXCLUDE_RE = re.compile(r"(?ix)universit|college|hospital|medical center|health system|library|libraries|private customer|\binc\b|\bllc\b|\bcorp\b|company|technologies|communications|telecom|broadband|solutions|association|foundation|church|charter school|academy|museum|chamber of commerce|credit union|\bbank\b|insurance|consulting|software|hosting|cloud|cooperative|high school|elementary|middle school|red cross|ymca")
FEDERAL_DOMAINS = {"ssa.gov","irs.gov","fbi.gov","doj.gov","dhs.gov","uscourts.gov","usps.com","usa.gov","whitehouse.gov","congress.gov","senate.gov","house.gov","supremecourt.gov","cia.gov","nsa.gov","federalreserve.gov","treasury.gov","state.gov","defense.gov","va.gov","hhs.gov","cdc.gov","fda.gov","epa.gov","usda.gov","energy.gov","nasa.gov","fema.gov","ice.gov","cbp.gov","atf.gov","dea.gov","usmarshals.gov","bop.gov","opm.gov","gsa.gov","sba.gov","sec.gov","fcc.gov","ftc.gov","dot.gov","faa.gov","tsa.gov","uscg.mil","army.mil","navy.mil","af.mil","marines.mil","spaceforce.mil","dod.gov","gao.gov","loc.gov","archives.gov","data.gov","sam.gov","login.gov","id.me"}
STATE_CODES = {"al","ak","az","ar","ca","co","ct","de","fl","ga","hi","id","il","in","ia","ks","ky","la","me","md","ma","mi","mn","ms","mo","mt","ne","nv","nh","nj","nm","ny","nc","nd","oh","ok","or","pa","ri","sc","sd","tn","tx","ut","vt","va","wa","wv","wi","wy","dc","pr","gu","vi","as","mp"}
DOMAIN_LOCAL_RE = re.compile(r"(?ix)county|city|town|village|borough|township|parish|sheriff|court|probation|parole|district|school|housing|transit|police|fire|municipal|clerk|assessor|election|juvenile|detention|jail|corrections|da\b|prosecutor|publicdefender|defender")

explicit_domains = {}
dom_path = f"{SEC_DIR}/localgov-domains.txt"
if os.path.exists(dom_path):
    for line in open(dom_path):
        line = line.strip()
        if not line or line.startswith("#"): continue
        parts = line.split(None, 1)
        explicit_domains[parts[0].lower()] = parts[1] if len(parts) > 1 else parts[0]

def classify_domain(domain):
    d = domain.lower().rstrip(".")
    reg = ".".join(d.split(".")[-2:]) if d.count(".") >= 1 else d
    if PROBATION_RE.search(d): return ("probation", d)
    if d in explicit_domains: return ("local", explicit_domains[d])
    if reg in explicit_domains: return ("local", explicit_domains[reg])
    if reg in FEDERAL_DOMAINS: return (None, None)
    if d.endswith(".gov"):
        labels = d.split(".")
        if len(labels) >= 2 and labels[-2] in STATE_CODES: return ("state", d)
        if DOMAIN_LOCAL_RE.search(d): return ("local", d)
        return ("state", d)
    if (d.endswith(".us") or d.endswith(".org") or d.endswith(".net")) and DOMAIN_LOCAL_RE.search(d):
        return ("local", d)
    return (None, None)

def classify_org(name):
    if not name: return (None, None)
    if PROBATION_RE.search(name): return ("probation", name)
    if EXCLUDE_RE.search(name): return (None, None)
    if LOCAL_RE.search(name): return ("local", name)
    return (None, None)

def load_state():
    try: return json.load(open(STATE_F))
    except Exception: return {"offsets": {}, "alerted": {}, "rdap_cache": {}, "journal_cursor": ""}
def save_state(st):
    json.dump(st, open(STATE_F, "w"))

def read_new(path, st, key):
    try:
        size = os.path.getsize(path)
    except OSError:
        return []
    off = st["offsets"].get(key, 0)
    if off > size: off = 0
    with open(path, errors="replace") as f:
        f.seek(off)
        lines = f.readlines()
        st["offsets"][key] = f.tell()
    return lines

def rdap_org(ip, st):
    cache = st.setdefault("rdap_cache", {})
    now = datetime.now(timezone.utc).timestamp()
    if ip in cache and now - cache[ip].get("ts", 0) < 7*86400:
        return cache[ip].get("org", "")
    org = ""
    try:
        req = urllib.request.Request(f"https://rdap.arin.net/registry/ip/{ip}", headers={"User-Agent": "CIOS-localgov-watch/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read().decode())
        for e in d.get("entities", []):
            try:
                for v in e.get("vcardArray", [None, []])[1]:
                    if v[0] == "fn": org = v[3]
            except Exception: pass
            if org: break
        if not org: org = d.get("name", "")
    except Exception:
        pass
    cache[ip] = {"org": org, "ts": now}
    return org

def rdns(ip):
    try: return socket.gethostbyaddr(ip)[0]
    except Exception: return ""

def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

events = []
def add_event(kind, entity, detail, src_ip="", domain=""):
    events.append({"ts": now_iso(), "host": HOST_TAG, "kind": kind, "entity": entity, "detail": detail, "src_ip": src_ip, "domain": domain})

def scan_phone_dns(st):
    for line in read_new("/var/log/cios-phone-dns.log", st, "phone_dns"):
        m = re.search(r"query\[[A-Z]+\]\s+(\S+)\s+from\s+(\S+)", line)
        if not m: continue
        domain, src = m.group(1), m.group(2)
        if src not in ("10.8.0.10", "fd08::10"): continue
        kind, entity = classify_domain(domain)
        if kind:
            add_event(f"phone-dns-{kind}", entity, f"phone DNS query {domain}", src_ip=src, domain=domain)

def scan_journal(st):
    cmd = ["journalctl", "-k", "--no-pager", "-o", "short-iso"]
    if st.get("journal_cursor"):
        cmd += ["--after-cursor", st["journal_cursor"]]
    else:
        cmd += ["--since", "-10min"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return
    lookups = 0
    for line in out.splitlines():
        m = re.search(r"GOVBAN-(STATE|TIER1|MIL|TOR|VPN)-(IN|OUT|FWD).*?SRC=(\S+).*?DST=(\S+)", line)
        if m:
            chain, src, dst = m.group(1), m.group(3), m.group(4)
            if chain == "STATE":
                add_event("govban-state-hit", f"{src}->{dst}", line.strip()[-300:], src_ip=src)
            continue
        m = re.search(r"\[UFW BLOCK\].*?SRC=(\S+).*?DST=(\S+).*?DPT=(\d+)", line)
        if m and lookups < 25:
            src = m.group(1)
            org = rdap_org(src, st); lookups += 1
            kind, entity = classify_org(org) if org else classify_org(rdns(src))
            if kind:
                add_event(f"ufw-drop-{kind}", entity, f"UFW drop src={src} org={org}", src_ip=src)
    try:
        cur = subprocess.run(["journalctl", "-k", "--no-pager", "-n", "1", "--show-cursor"], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"-- cursor: (\S+)", cur)
        if m: st["journal_cursor"] = m.group(1)
    except Exception:
        pass

def scan_sshd(st):
    lookups = 0
    for unit in ("ssh", "sshd"):
        try:
            out = subprocess.run(["journalctl", "-u", unit, "--since", "-10min", "--no-pager"], capture_output=True, text=True, timeout=60).stdout
        except Exception:
            continue
        for line in out.splitlines():
            m = re.search(r"(Failed password|Invalid user|Connection closed by invalid user).*?from (\d+\.\d+\.\d+\.\d+)", line)
            if m and lookups < 25:
                src = m.group(2)
                org = rdap_org(src, st); lookups += 1
                kind, entity = classify_org(org) if org else classify_org(rdns(src))
                if kind:
                    add_event(f"sshd-attempt-{kind}", entity, f"sshd attempt src={src} org={org}", src_ip=src)

def tg_alert(entity, detail):
    key = f"localgov-{re.sub(r'[^A-Za-z0-9]+','-',entity)[:60]}-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}"
    msg = f"LOCAL-GOV ATTEMPT: {entity}\n{detail}\n{now_iso()} host={HOST_TAG}"
    try:
        r = subprocess.run(["/root/cios/bin/tg-notify", "--kind", "alert", "--dedupe", key, msg], capture_output=True, text=True, timeout=60)
        return r.returncode
    except Exception:
        return -1

def main():
    st = load_state()
    scan_phone_dns(st)
    scan_journal(st)
    scan_sshd(st)
    if CENTRAL:
        incoming = f"{STATE_DIR}/localgov-incoming"
        for fn in sorted(os.listdir(incoming)):
            if fn.endswith("-events.jsonl"):
                for line in read_new(f"{incoming}/{fn}", st, f"incoming:{fn}"):
                    try: events.append(json.loads(line))
                    except Exception: pass
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    alerted = st.setdefault("alerted", {})
    new_alerts = 0
    with open(EVENTS_F, "a") as f:
        for ev in events:
            f.write(json.dumps(ev) + "\n")
            if CENTRAL:
                akey = f"{ev['entity']}|{today}"
                if akey not in alerted:
                    rc = tg_alert(ev["entity"], f"{ev['kind']}: {ev['detail']}")
                    alerted[akey] = {"ts": now_iso(), "tg_rc": rc}
                    new_alerts += 1
    if CENTRAL:
        total = 0; recent = []
        try:
            lines = open(EVENTS_F).readlines()
            total = len(lines)
            recent = [json.loads(l) for l in lines[-50:]]
        except Exception:
            pass
        cutoff = datetime.now(timezone.utc).timestamp() - 86400
        last24 = [e for e in recent if e.get("ts", "") >= datetime.fromtimestamp(cutoff, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")]
        summary = {"total_events": total, "events_24h": len(last24), "entities_24h": sorted({e["entity"] for e in last24}), "new_alerts_this_run": new_alerts, "last_events": recent[-10:], "updated": now_iso()}
        json.dump(summary, open(f"{STATE_DIR}/localgov-alerts-summary.json", "w"), indent=1)
    else:
        key = os.environ.get("SHIP_KEY", "")
        dest = os.environ.get("SHIP_DEST", "root@10.8.0.1")
        if key and os.path.exists(EVENTS_F):
            subprocess.run(["scp", "-i", key, "-o", "StrictHostKeyChecking=accept-new", "-o", "BatchMode=yes", EVENTS_F, f"{dest}:{STATE_DIR}/localgov-incoming/{HOST_TAG}-events.jsonl"], capture_output=True, timeout=60)
    save_state(st)
    print(f"events={len(events)} new_alerts={new_alerts} central={CENTRAL}")

if __name__ == "__main__":
    main()
