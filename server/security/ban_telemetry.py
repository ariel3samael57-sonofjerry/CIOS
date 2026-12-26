#!/usr/bin/env python3
"""CIOS gov-ban telemetry (#7078 real implementation, 2026-12-11).
Parses GOVBAN kernel log lines via journald cursor, appends /root/cios/security/ban-hits.jsonl,
snapshots nft counters, writes summary for the security sweep + weekly report."""
import json, subprocess, re, ipaddress, os, datetime, collections
SEC="/root/cios/security"
STATE=f"{SEC}/.ban-telemetry-state.json"; JSONL=f"{SEC}/ban-hits.jsonl"
def parse_banlist(path=f"{SEC}/gov-ip-banlist.txt"):
    tier=None; out=[]
    for line in open(path):
        s=line.strip()
        if s.startswith("## TIER1-V6"): tier="T1V6"; continue
        if s.startswith("## MIL-V6"): tier="MILV6"; continue
        if s.startswith("## MIL"): tier="MIL"; continue
        if s.startswith("## STATELOCAL"): tier="STATE"; continue
        if s.startswith("## TIER1"): tier="T1"; continue
        if s.startswith("## TIER2"): tier="T2"; continue
        if s.startswith("##"): tier=None; continue
        if not s or s.startswith("#") or s.startswith("EXCLUDE"): continue
        tok=s.split()[0]
        if tier: out.append((ipaddress.ip_network(tok), tier, tok))
    for fname,label in [("tor-exit.txt","TOR"),("tor-exit-v6.txt","TOR"),("vpn-egress.txt","VPN"),("vpn-egress-v6.txt","VPN")]:
        fp=f"{SEC}/{fname}"
        if os.path.exists(fp):
            for line in open(fp):
                s=line.strip()
                if s and not s.startswith("#"):
                    tok=s.split()[0]
                    try: out.append((ipaddress.ip_network(tok), label, tok))
                    except ValueError: pass
    order={"MIL":0,"STATE":1,"T1":2,"T2":3,"MILV6":4,"T1V6":5,"TOR":6,"VPN":7}
    out.sort(key=lambda x: order.get(x[1],9))
    return out
RANGES=parse_banlist()
def lookup(ip):
    try: a=ipaddress.ip_address(ip)
    except Exception: return (None,None)
    for net,tier,raw in RANGES:
        if a in net: return (raw,tier)
    return (None,None)
state={}
if os.path.exists(STATE):
    try: state=json.load(open(STATE))
    except Exception: state={}
cmd=["journalctl","-k","--no-pager","-o","json"]
if state.get("cursor"): cmd += ["--after-cursor", state["cursor"]]
else: cmd += ["--since","-3 hours"]
r=subprocess.run(cmd,capture_output=True,text=True)
new=0; cursor=state.get("cursor")
pat=re.compile(r"GOVBAN-([A-Z0-9]+)-(IN|OUT).*?SRC=(\S+).*?DST=(\S+).*?PROTO=(\S+)(?:.*?DPT=(\d+))?")
with open(JSONL,"a") as f:
    for line in r.stdout.splitlines():
        try: e=json.loads(line)
        except Exception: continue
        cursor=e.get("__CURSOR",cursor)
        msg=e.get("MESSAGE","")
        m=pat.search(msg)
        if not m: continue
        tier=m.group(1); direction=m.group(2); src=m.group(3); dst=m.group(4); proto=m.group(5); dpt=m.group(6)
        hit_ip = src if direction=="IN" else dst
        rng,t2 = lookup(hit_ip)
        ts=int(e.get("__REALTIME_TIMESTAMP","0"))/1e6
        rec={"ts":datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).isoformat(),"src":src,"dst":dst,"range":rng,"tier":tier,"port":int(dpt) if dpt else None,"proto":proto,"dir":direction,"action":"drop"}
        f.write(json.dumps(rec)+"\n"); new+=1
json.dump({"cursor":cursor},open(STATE,"w"))
# counters snapshot
counters={}
nr=subprocess.run(["nft","list","table","inet","cios_govban"],capture_output=True,text=True)
table_present = nr.returncode==0
chain=None
for line in nr.stdout.splitlines():
    cm=re.search(r"chain (\w+)",line)
    if cm: chain=cm.group(1)
    m=re.search(r"@(\w+) counter packets (\d+) bytes (\d+) (drop|accept)",line)
    if m and chain: counters[f"{chain}:{m.group(1)}:{m.group(4)}"]={"packets":int(m.group(2)),"bytes":int(m.group(3))}
# aggregate last 7d
hits=[]
if os.path.exists(JSONL):
    for line in open(JSONL):
        try: hits.append(json.loads(line))
        except Exception: pass
now=datetime.datetime.now(datetime.timezone.utc)
week=[h for h in hits if (now-datetime.datetime.fromisoformat(h["ts"])).days<7]
by_tier=collections.Counter(str(h["tier"]) for h in week); by_range=collections.Counter(h["range"] for h in week if h["range"]); by_dir=collections.Counter(h["dir"] for h in week)
summary={"generated":now.isoformat(),"table_present":table_present,"new_hits_this_run":new,"hits_7d":len(week),"by_tier":dict(by_tier),"by_dir":dict(by_dir),"top_ranges":by_range.most_common(10),"counters":counters}
json.dump(summary,open(f"{SEC}/ban-hits-summary.json","w"),indent=1)
json.dump(summary,open(f"{SEC}/govban-telemetry.json","w"),indent=1)
if os.path.isdir("/root/cios/state"):
    json.dump(summary,open("/root/cios/state/govban-telemetry.json","w"),indent=1)
rep=[f"# Gov-ban weekly report {now.date()}","",f"Table live: {table_present} | hits (7d): {len(week)} | by tier: {dict(by_tier)} | by dir: {dict(by_dir)}","","Top ranges:"]
rep += [f"- {r}: {n}" for r,n in by_range.most_common(10)] or ["- none"]
rep += ["","Counters:"] + [f"- {k}: {v['packets']} pkts" for k,v in counters.items()]
open(f"{SEC}/ban-hits-weekly.md","w").write("\n".join(rep)+"\n")
print(json.dumps({"new":new,"hits_7d":len(week),"table":table_present}))
