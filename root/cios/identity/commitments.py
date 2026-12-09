#!/usr/bin/env python3
"""PER-5 commitments ledger (minimal)."""
import json, sys, datetime
LEDGER = "/root/cios/identity/commitments.json"
SCHEMA = {"id", "made_at", "counterparty", "promise", "due", "status", "evidence", "provenance", "reason"}
def load(): return json.load(open(LEDGER)) if open(LEDGER).read().strip() else []
def save(d): json.dump(d, open(LEDGER, "w"), indent=2)
def add(c): d=load(); d.append(c); save(d)
def list_open(): return [c for c in load() if c["status"]=="open"]
def overdue(today): return [c for c in list_open() if c["due"] < today]
def close(cid, evidence):
    d=load()
    for c in d:
        if c["id"]==cid and c["status"]=="open":
            if not evidence: raise ValueError("evidence required")
            c["status"]="kept"; c["evidence"]=evidence; save(d); return
    raise KeyError(cid)
def renegotiate(cid, counterparty, new_due):
    d=load()
    for c in d:
        if c["id"]==cid:
            c["status"]="renegotiated"; c["counterparty"]=counterparty; c["due"]=new_due; save(d); return
    raise KeyError(cid)
def seed():
    today = datetime.date.today().isoformat()
    add({"id":"c1","made_at":today,"counterparty":"Adam","promise":"CIOS-7B eval","due":today,"status":"open","evidence":"","provenance":"journal","reason":""})
if __name__ == "__main__":
    if sys.argv[1]=="seed": seed()
    elif sys.argv[1]=="list": print(list_open())
    elif sys.argv[1]=="overdue": print(overdue(sys.argv[2]))
    elif sys.argv[1]=="close": close(sys.argv[2], sys.argv[3])
    elif sys.argv[1]=="reneg": renegotiate(sys.argv[2], sys.argv[3], sys.argv[4])
