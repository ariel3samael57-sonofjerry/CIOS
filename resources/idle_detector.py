import json, time, os
LEDGER="/root/cios/resources/ledger.json"
LOG="/root/cios/resources/action-log.jsonl"
DRY=True
def check_idle(ledger):
    with open(ledger) as f: d=json.load(f)
    if d.get("gpu_idle") and d.get("jobs_pending"): return "stage_gpu"
    if d.get("cap_unused",0)>0.5 and d.get("reset_h",0)<6: return "rebalance"
    if d.get("load",9)<2 and d.get("runnable",0)>0: return "adjust_weights"
    if d.get("boinc_susp",0)>12 and d.get("load",9)<2: return "boinc_resume"
    return None
def act(c): 
    with open(LOG,"a") as f: f.write(json.dumps({"ts":time.time(),"cond":c,"action":"would-act" if DRY else c})+ "\n")
