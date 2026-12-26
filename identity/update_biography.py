#!/usr/bin/env python3
import sqlite3, json, hashlib, sys
from datetime import date
DB = "file:/root/cios/queue.db?mode=ro"
ID = "/root/cios/identity/identity.json"
def append(ev):
    h = hashlib.sha256((ev["source"]+ev["date"]+ev["event"]).encode()).hexdigest()
    with open(ID) as f: j = json.load(f)
    if any(e.get("hash")==h for e in j.get("biography",[])): return False
    j.setdefault("biography",[]).append({**ev,"hash":h})
    with open(ID,"w") as f: json.dump(j,f,indent=2)
    return True
if __name__=="__main__": print(append({"date":str(date.today()),"event":sys.argv[1],"source":sys.argv[2],"category":"milestone"}))
