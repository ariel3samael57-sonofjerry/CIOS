#!/usr/bin/env python3
"""Pre-backup disk headroom guard. Newest set never removed; only verified
older sets pruned; hold flag written if projected free < floor."""
import argparse, json, os, shutil, sqlite3, subprocess, sys, time
SETS_GLOB="/root/server-backup-20*"
STATE="/root/cios/state/backup-headroom-guard.json"
HOLD="/root/cios/state/backup-hold.json"
LOG="/root/cios/out/admin/backup-headroom-guard.log"
def sets():
    import glob
    out=[]
    for p in sorted(glob.glob(SETS_GLOB)):
        if not os.path.isdir(p): continue
        size=sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk(p) for f in fs)
        verified=os.path.exists(os.path.join(p,"SHA256SUMS.txt"))
        out.append({"path":p,"bytes":size,"verified_manifest":verified})
    return out
def queue_health():
    try:
        c=sqlite3.connect("file:/root/cios/queue/queue.db?mode=ro",uri=True,timeout=5)
        rows=dict(c.execute("select state,count(*) from jobs group by state").fetchall())
        return {"states":rows,"running":rows.get("running",0),"pending":rows.get("pending",0),"moving":rows.get("running",0)>0,"note":"updated_at stale, not used"}
    except Exception as e: return {"error":str(e),"moving":None}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--preview",action="store_true")
    ap.add_argument("--floor-gb",type=float,default=float(os.environ.get("HEADROOM_FLOOR_GB","0")))
    a=ap.parse_args()
    free_before=shutil.disk_usage("/").free
    ss=sets(); newest=ss[-1] if ss else None
    # measured floor: max(20G, 2x newest set) unless override (preview sim)
    floor=int(a.floor_gb*1e9) if a.floor_gb else max(20_000_000_000, 2*(newest["bytes"] if newest else 0))
    expected=newest["bytes"] if newest else 3_000_000_000
    projected=free_before-expected
    dupes=[s["path"] for s in ss[:-1]]  # older sets = duplicate generations
    pruned=[]; held=False
    if projected<floor:
        for s in ss[:-1]:  # never newest
            if projected>=floor: break
            if not s["verified_manifest"]: continue  # never unverified
            if a.preview: pruned.append(s["path"]+" (preview, not removed)")
            else:
                shutil.rmtree(s["path"]); pruned.append(s["path"])
            projected+=s["bytes"]
        held=projected<floor
    free_after=shutil.disk_usage("/").free
    report={"ts_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"preview":a.preview,
      "free_before_gb":round(free_before/1e9,1),"free_after_gb":round(free_after/1e9,1),
      "floor_gb":round(floor/1e9,1),"expected_new_set_gb":round(expected/1e9,2),
      "projected_free_gb":round(projected/1e9,1),
      "sets":[{"path":s["path"],"gb":round(s["bytes"]/1e9,2),"verified":s["verified_manifest"]} for s in ss],
      "duplicate_older_sets":dupes,"newest_kept":newest["path"] if newest else None,
      "pruned":pruned,"decision":"HOLD" if held else "START","queue":queue_health()}
    if not a.preview:
        os.makedirs(os.path.dirname(STATE),exist_ok=True)
        json.dump(report,open(STATE,"w"),indent=1)
        if held: json.dump(report,open(HOLD,"w"),indent=1)
        elif os.path.exists(HOLD): os.remove(HOLD)
        with open(LOG,"a") as f: f.write(json.dumps(report)+"\n")
    print(json.dumps(report,indent=1)); return 2 if held else 0
if __name__=="__main__": sys.exit(main())
