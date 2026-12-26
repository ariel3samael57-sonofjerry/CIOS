#!/usr/bin/env python3
"""Persist/restore cios_conduct sets across reboot. save|restore"""
import subprocess, json, ipaddress, os, sys
DET="/root/cios/security/detect"; STATE=f"{DET}/state"
NEVER=["9.9.9.9","10.8.0.0/24","18.225.180.43","20.250.0.0/16","77.216.0.0/16","87.81.0.0/16","99.86.0.0/16","104.16.0.0/12","127.0.0.0/8","140.82.112.0/20","149.112.112.112","149.154.160.0/20","169.254.0.0/16","172.31.0.0/16","172.64.0.0/13","195.179.224.53","209.126.15.53"]
PROTECT=[ipaddress.ip_network(x) for x in NEVER]
def elems(name):
    r=subprocess.run(["nft","-j","list","set","inet","cios_conduct",name],capture_output=True,text=True)
    if r.returncode: return []
    out=[]
    for o in json.loads(r.stdout)["nftables"]:
        s=o.get("set")
        if s:
            for e in s.get("elem",[]):
                v=e.get("elem",{}).get("val",e) if isinstance(e,dict) else e
                if isinstance(v,dict) and "prefix" in v: out.append(f"{v['prefix']['addr']}/{v['prefix']['len']}")
                elif isinstance(v,str): out.append(v)
    return out
def clean_conduct(ips):
    keep=[]
    for ip in ips:
        try: a=ipaddress.ip_address(ip.split("/")[0])
        except Exception: continue
        if any(a in p for p in PROTECT): continue
        keep.append(ip)
    return sorted(set(keep))
def write_nft(path,setname,items,timeout=False,flush=True):
    os.makedirs(STATE,exist_ok=True)
    lines=[]
    if flush: lines.append(f"flush set inet cios_conduct {setname}")
    for i in range(0,len(items),500):
        chunk=items[i:i+500]
        body=", ".join(f"{x} timeout 7d" if timeout else x for x in chunk)
        lines.append(f"add element inet cios_conduct {setname} {{ {body} }}")
    tmp=path+".tmp"; open(tmp,"w").write("\n".join(lines)+"\n"); os.replace(tmp,path)
def save():
    c=clean_conduct(elems("conduct_ban")); f=elems("feed_drop")
    # never shrink state on degraded boot: keep larger existing conduct state
    old=f"{STATE}/conduct_ban.nft"
    if os.path.exists(old) and len(c)<100:
        print(f"save skipped conduct shrink guard live={len(c)}"); 
    else:
        write_nft(old,"conduct_ban",c,timeout=True)
    if f: write_nft(f"{STATE}/feed_drop.nft","feed_drop",sorted(set(f)))
    write_nft(f"{STATE}/never_ban.nft","never_ban",NEVER)
    print(f"saved conduct={len(c)} feed={len(f)} never={len(NEVER)}")
def restore():
    # ensure never_ban set exists, purge protected from conduct, then load state (additive for conduct)
    subprocess.run(["nft","add","set","inet","cios_conduct","never_ban","{ type ipv4_addr; flags interval; }"],capture_output=True)
    for name in ["never_ban","feed_drop","conduct_ban"]:
        p=f"{STATE}/{name}.nft"
        if os.path.exists(p):
            txt=open(p).read()
            if name=="conduct_ban": txt="\n".join(l for l in txt.splitlines() if not l.startswith("flush"))+"\n"
            r=subprocess.run(["nft","-f","-"],input=txt,capture_output=True,text=True)
            print(name,"rc",r.returncode,r.stderr[:200])
    # purge any protected already live in conduct_ban
    for ip in elems("conduct_ban"):
        if ip not in clean_conduct([ip]):
            subprocess.run(["nft","delete","element","inet","cios_conduct","conduct_ban","{",ip,"}"],capture_output=True)
            print("purged protected",ip)
if __name__=="__main__":
    (save if sys.argv[1]=="save" else restore)()
