import json, re, sqlite3, subprocess, collections
OUT=[]
def emit(kind,value,src,host,ts):
    value=str(value).replace("|","/").replace("\n"," ")[:120]
    OUT.append(f"{kind}|{value}|{src}|{host}|{ts}")
# canary logs: kamatera via ssh, ec2 local pull already in classifier events; read kamatera directly
raw=open("canary-kamatera.jsonl").read()+open("canary-ec2.jsonl").read()
own={"-","77.216.221.30","::ffff:77.216.221.30","195.88.24.195","18.225.180.43","10.8.0.1","10.8.0.4"}
for line in raw.splitlines():
    try: r=json.loads(line)
    except: continue
    src=r.get("src","").replace("::ffff:","")
    if src in own or r.get("event"): continue
    ts=r.get("ts",0); dp=r.get("dport")
    if r.get("ja3"): emit("ja3",r["ja3"],src,"kamatera",ts)
    if r.get("tcp_fp"): emit("tcp",r["tcp_fp"],src,"kamatera",ts)
    hr=r.get("http_req","") or ""
    m=re.search(r"User-Agent: ([^\r\n]+)",hr)
    if m: emit("ua",m.group(1),src,"kamatera",ts)
    mp=re.search(r"^(GET|POST|HEAD) (\S+)",hr)
    if mp: emit("http_path",mp.group(2),src,"kamatera",ts)
    if hr.startswith("t3 "): emit("proto","weblogic-t3",src,"kamatera",ts)
    d=r.get("data","") or ""
    if dp==3389 and d.startswith("03000013"): emit("proto","rdp-x224",src,"kamatera",ts)
    if dp==23 and d=="fffd01": emit("proto","telnet-iac-do-echo",src,"kamatera",ts)
    if dp==23 and d=="": emit("proto","telnet-bare-connect",src,"kamatera",ts)
    if dp==5900: emit("proto","vnc-connect",src,"kamatera",ts)
    if r.get("ssh_client"): emit("ssh_client",r["ssh_client"],src,"kamatera",ts)
# enrich attributions
C=sqlite3.connect("/root/cios/state/detect.db")
for ip,asn,asname,rdns,org,ts in C.execute("SELECT ip,asn,asname,rdns,org,ts FROM enrich"):
    emit("asn_org",f"AS{asn} {asname}",ip,"contabo",ts)
    if rdns: emit("rdns",rdns,ip,"contabo",ts)
# alert scanner attributions 7d
rows=[json.loads(l) for l in open("/root/cios/state/detect-alerts.jsonl")]
cut=max(r["ts"] for r in rows)-7*86400
for r in rows:
    if r["ts"]<cut: continue
    m=re.search(r"scanner=(\S+)",r["msg"])
    srcm=re.search(r"(\d+\.\d+\.\d+\.\d+)",r["msg"])
    if m and srcm: emit("scanner_attrib",m.group(1),srcm.group(1),"contabo",r["ts"])
# ssh behavioral: invalid users contabo auth.log
try:
    for line in open("/var/log/auth.log",errors="replace"):
        m=re.search(r"Invalid user (\S+) from (\d+\.\d+\.\d+\.\d+)",line)
        if m: emit("ssh_user",m.group(1),m.group(2),"contabo",0)
except FileNotFoundError: pass
open("/root/cios/security/siege-intel/swintel/observed.tsv","w").write("\n".join(OUT)+"\n")
c=collections.Counter(l.split("|")[0] for l in OUT)
print("observed lines:",len(OUT)); print(c.most_common())
