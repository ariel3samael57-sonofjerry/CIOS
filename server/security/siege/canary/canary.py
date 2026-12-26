#!/usr/bin/env python3
"""SEAL SIEGE defensive canary: shadow/propose-only. executed=false always.
No firewall, ban, or Telegram actions. Guards dispose; this only classifies."""
import subprocess, json, collections, datetime, os, sys
BASE="/root/cios/security/siege/canary"; STATE=os.path.join(BASE,"state"); os.makedirs(STATE,exist_ok=True)
chunk=os.path.join(STATE,"chunk.log")
# last 2000 auth lines (bounded for interpreter cap)
subprocess.run(f"tail -n 2000 /var/log/auth.log > {chunk}",shell=True,check=False)
r=subprocess.run(["python3","/root/cios/repo/contrib/seal/sealc.py","run","/root/cios/security/siege/siege_classify.seal",chunk],capture_output=True,text=True,timeout=600,cwd="/root/cios/security/siege")
counts=collections.Counter(); proposals=[]
for line in r.stdout.splitlines():
    cls=line.split("|",1)[0]; counts[cls]+=1
    if cls not in ("benign-baseline","unclassified") and len(proposals)<50:
        proposals.append({"class":cls,"event":line[:300],"executed":False,"action":"propose-only"})
rec={"ts":datetime.datetime.now(datetime.timezone.utc).isoformat(),"executed":False,"mode":"shadow-propose-only","rc":r.returncode,"total":sum(counts.values()),"counts":dict(counts),"proposals":proposals}
with open(os.path.join(STATE,"canary.jsonl"),"a") as f: f.write(json.dumps(rec)+"\n")
with open(os.path.join(STATE,"latest.json"),"w") as f: json.dump(rec,f,indent=1)
print(json.dumps({k:rec[k] for k in ("ts","executed","mode","rc","total","counts")}))
sys.exit(0 if r.returncode==0 else 1)
