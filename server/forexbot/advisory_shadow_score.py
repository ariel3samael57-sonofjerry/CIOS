#!/usr/bin/env python3
"""Grade advisory shadow vs paper/shadow. Paper-only; reads logs, writes state.
Advisory pnl = shadow pnl scaled by advisory_risk/config_risk (0.2%) when
advisory action=take, else 0. Replay advisories excluded from headline.
Enrichment (validated Mellum) supersedes deterministic advisory per signal.
"""
import json, os
from zoneinfo import ZoneInfo
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/root/cios/forexbot/state")
ADV, OUTC, DEST = BASE/"advisory-shadow.jsonl", BASE/"scalp-shadow-outcomes.jsonl", BASE/"advisory-grading-state.json"
CFG_RISK = 0.2

def load(p):
    if not p.exists(): return []
    out=[]
    for l in p.read_text().splitlines():
        if l.strip():
            try: out.append(json.loads(l))
            except Exception: pass
    return out

def agg(rows):
    n=len(rows); w=sum(1 for r in rows if r["pnl"]>0); l=sum(1 for r in rows if r["pnl"]<0)
    net=round(sum(r["pnl"] for r in rows),2); net_r=round(sum(r["r"] for r in rows),3)
    return {"n":n,"wins":w,"losses":l,"net_usd":net,"net_r":net_r,
            "expectancy_r":round(net_r/n,4) if n else None}

def main():
    et_today=datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")
    if et_today in ("2026-12-25","2027-01-01") or os.environ.get("FOREX_HOLIDAY_GUARD_DATE") in ("2026-12-25","2027-01-01"):
        print(f"advisory-score: closed session {et_today} ET, grading suppressed")
        return
    adv={}; replay=0; enrich_ok=0; enrich_rejected=0
    for r in load(ADV):
        if r.get("type")=="advisory":
            if r.get("replay"): replay+=1; continue
            adv[r["signal_key"]]=r
        elif r.get("type")=="enrichment":
            k=r.get("signal_key")
            if r.get("model_status")=="ok":
                enrich_ok+=1
                if k in adv: adv[k]={**adv[k],"advisory":r["advisory"],"model_status":"ok"}
            elif str(r.get("model_status","")).startswith("rejected"):
                enrich_rejected+=1
    outcomes={(o["pair"],o["signal_time"]):o for o in load(OUTC) if o.get("scored")}
    rows=[]; pending=0
    for k,r in adv.items():
        o=outcomes.get((r["pair"],r["signal_time"]))
        if not o: pending+=1; continue
        a=r["advisory"]; ratio=(a["risk_pct"]/CFG_RISK) if a["action"]=="take" else 0.0
        rows.append({"key":k,"action":a["action"],"source":a.get("source"),
                     "paper_decision":r.get("paper_decision"),
                     "pnl":round(o["pnl_usd"]*ratio,2),"r":round(o["r_multiple"]*ratio,3),
                     "shadow_pnl":o["pnl_usd"],"paper_pnl":o.get("paper_pnl_usd")})
    state={"updated":datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "executed":False,"advisories":len(adv),"graded":len(rows),"pending_outcome":pending,
           "replay_excluded":replay,"enrichment_ok":enrich_ok,"enrichment_rejected":enrich_rejected,
           "advisory_all":agg(rows),
           "advisory_take":agg([r for r in rows if r["action"]=="take"]),
           "advisory_skip_avoided_shadow_net_usd":round(sum(r["shadow_pnl"] for r in rows if r["action"]=="skip"),2),
           "shadow_same_signals_net_usd":round(sum(r["shadow_pnl"] for r in rows),2),
           "paper_same_signals_net_usd":round(sum(r["paper_pnl"] or 0 for r in rows),2),
           "agreement_with_paper":sum(1 for r in rows if (r["action"]=="take")==(r["paper_decision"]=="taken")),
           "method":"advisory pnl = shadow pnl * advisory_risk/0.2% if take else 0; replay excluded; validated Mellum enrichment supersedes deterministic"}
    DEST.write_text(json.dumps(state,indent=1))
    print(json.dumps(state))

if __name__=="__main__":
    main()
