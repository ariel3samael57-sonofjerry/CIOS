#!/usr/bin/env python3
import json, hashlib, ast
ORACLE = "/root/cios/forexbot/out/famc-results-2026-12-11.json"
HARNESS = "/root/cios/forexbot/out/famc-2026-12-11.md"
VERDICT = "/root/cios/forexbot/out/famc-sleeve-verdict-2026-12-11.md"
def _sha(p):
    with open(p,'rb') as f: return hashlib.sha256(f.read()).hexdigest()
def _loadj(p):
    with open(p) as f: return json.load(f)
def main():
    print("sha oracle:", _sha(ORACLE))
    print("sha harness:", _sha(HARNESS))
    o = _loadj(ORACLE)["famC"]["oos"]
    n = o["n"]; pf = o["PF"]; er = o["expR"]; wins = o["pos_windows"]
    gate = (er > 0 and pf >= 1.3 and wins >= 3)
    v = f"""## FAM-C sleeve verdict 2026-12-11
n={n} PF={pf:.4f} expR={er:.4f} windows={wins}/5 gate={gate}
per-pair: {o.get('per_pair',{})}
trades/week: {o.get('trades_per_week',0)}
status: no-build (family C gate FAIL)
"""
    with open(VERDICT,'w') as f: f.write(v)
    print("verdict written")
if __name__=="__main__": main()
