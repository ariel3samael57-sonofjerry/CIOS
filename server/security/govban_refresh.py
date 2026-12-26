#!/usr/bin/env python3
"""CIOS gov-ban weekly refresh check (#7077 cadence arm, 2026-12-11).
Re-resolves dependency hostnames + overlap check, verifies live nft sets match banlist,
RDAP spot-verifies Tier1 registry ownership. Report-only: never auto-applies changes."""
import json, socket, ipaddress, subprocess, datetime, urllib.request, os
SEC="/root/cios/security"
def parse(path):
    tier=None; sets={"exclude":[],"tier1":[],"tier2":[],"mil":[],"state":[],"protect":[]}
    for line in open(path):
        s=line.strip()
        if s.startswith("## EXCLUDE"): tier="exclude"; continue
        if s.startswith("## MIL"): tier="mil"; continue
        if s.startswith("## STATELOCAL"): tier="state"; continue
        if s.startswith("## TIER1"): tier="tier1"; continue
        if s.startswith("## TIER2"): tier="tier2"; continue
        if s.startswith("## PROTECTED"): tier="protect"; continue
        if not s: continue
        if s.startswith("# PROTECT"): sets["protect"].append(s.split()[2]); continue
        if s.startswith("#"): continue
        tok=s.split()[0]
        if tok=="EXCLUDE": sets["exclude"].append(s.split()[1]); continue
        if tier in sets: sets[tier].append(tok)
    return sets
sets=parse(f"{SEC}/gov-ip-banlist.txt")
nets={k:[ipaddress.ip_network(x) for x in v] for k,v in sets.items()}
def verdict(ip):
    a=ipaddress.ip_address(ip)
    for k in ["exclude","protect"]:
        if any(a in n for n in nets[k]): return "SAFE-"+k
    for k in ["tier1","tier2","mil","state"]:
        for n in nets[k]:
            if a in n: return "BANNED-"+k+" "+str(n)
    return "clear"
hosts=["github.com","api.github.com","raw.githubusercontent.com","huggingface.co","api-fxpractice.oanda.com","api-fxtrade.oanda.com","api.telegram.org","api.x.ai","api.groq.com","openrouter.ai","pypi.org"]
now=datetime.datetime.now(datetime.timezone.utc)
lines=[f"# Gov-ban refresh check {now.isoformat()}",""]
collisions=[]
for h in hosts:
    try: ips=sorted({r[4][0] for r in socket.getaddrinfo(h,443,socket.AF_INET)})
    except Exception as e: lines.append(f"- {h}: RESOLVE-FAIL {e}"); continue
    vs=[(ip,verdict(ip)) for ip in ips]
    lines.append(f"- {h}: {vs}")
    collisions += [(h,ip,v) for ip,v in vs if v.startswith("BANNED")]
for fname,label in [("tor-exit.txt","tor"),("vpn-egress.txt","vpn")]:
    fp=f"{SEC}/{fname}"
    if os.path.exists(fp):
        tnets=[]
        for line in open(fp):
            s=line.strip()
            if s and not s.startswith("#"):
                try: tnets.append(ipaddress.ip_network(s.split()[0]))
                except ValueError: pass
        for h in hosts:
            try: ips=sorted({r[4][0] for r in socket.getaddrinfo(h,443,socket.AF_INET)})
            except Exception: continue
            for ip in ips:
                a=ipaddress.ip_address(ip)
                if any(a in n for n in tnets) and verdict(ip).startswith("SAFE") is False:
                    collisions.append((h,ip,"IN-"+label+"-SET"))
lines.append(f"\nDependency collisions: {collisions if collisions else 'NONE'}")
nr=subprocess.run(["nft","list","table","inet","cios_govban"],capture_output=True,text=True)
lines.append(f"Live table present: {nr.returncode==0}")
for tier in ["tier1","tier2","mil","state"]:
    missing=[x for x in sets[tier] if x.split("/")[0] not in nr.stdout]
    lines.append(f"{tier}: {len(sets[tier])} ranges, spot-missing in live set text: {missing[:5] if missing else 'none'} (collapsed forms may differ)")
lines.append("\nRDAP spot-check (first IP per Tier1 range, org name):")
for raw in sets["tier1"][:61]:
    ip=str(ipaddress.ip_network(raw).network_address)
    try:
        req=urllib.request.Request(f"https://rdap.org/ip/{ip}",headers={"Accept":"application/rdap+json","User-Agent":"cios-govban-refresh"})
        d=json.load(urllib.request.urlopen(req,timeout=10))
        lines.append(f"- {raw}: {d.get('name','?')} handle={d.get('handle','?')}")
    except Exception as e:
        lines.append(f"- {raw}: RDAP-FAIL {type(e).__name__}")
path=f"{SEC}/govban-refresh-{now.strftime('%Y%m%d')}.md"
open(path,"w").write("\n".join(lines)+"\n")
json.dump({"generated":now.isoformat(),"collisions":collisions,"table_present":nr.returncode==0,"report":path},open("/root/cios/state/govban-refresh.json","w"),indent=1)
if collisions:
    open(f"{SEC}/GOVBAN-COLLISION-ALERT.txt","w").write(json.dumps(collisions,indent=1))
print(path, "collisions:", collisions if collisions else "NONE")
