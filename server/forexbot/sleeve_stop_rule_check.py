#!/usr/bin/env python3
"""Forex sleeve stop-rule grading check. Paper-only, read-only grading.
Frozen v1 (Adam approved 2026-12-21 21:25 ET, tighter): 50 graded trades
or 2027-01-15, whichever first; gate OOS expectancy > 0 AND PF >= 1.3
on corrected spreads, else flag for parking (approval first).
Graded input convention per sleeve: state/sleeve-<jobid>-graded.jsonl,
one JSON line per graded paper trade with numeric pnl (corrected spread)
and optional r. Missing file = 0 graded (honest zero).
Never places orders, never touches guards/entry rules."""
import json, os, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo

STATE = "/root/cios/forexbot/state"
REGISTRY = os.path.join(STATE, "sleeve-stop-rules.json")
VERDICTS = os.path.join(STATE, "sleeve-stop-rule-verdicts.json")
FROZEN = {
    "version": 2,
    "approved": "2026-12-21T21:25-05:00",
    "sample_size": 50,
    "decision_date": "2027-01-15",
    "gate": {"oos_expectancy_gt": 0, "profit_factor_gte": 1.3,
             "basis": "corrected spreads"},
    "sleeves": [
        {"job": 15417, "name": "Scalp variant from 73 graded signals (expedite #15018)"},
        {"job": 15418, "name": "Rates-differential signal (expedite #12428)"},
        {"job": 15419, "name": "New signal families sweep"},
        {"job": 15420, "name": "Short-selling sleeve design + gate test"},
        {"job": 17078, "name": "FOREX-SWING 4h/daily high-ADX (approved 2026-12-24)"},
    ],
    "history": [{"version": 1, "date": "2026-12-21",
                 "reason": "Adam chose tighter thresholds over proposed 100/Jan 31"},
                {"version": 2, "date": "2026-12-26",
                 "reason": "swing #17078 added under identical thresholds"}],
}

def load_registry():
    if os.path.exists(REGISTRY):
        with open(REGISTRY) as f:
            return json.load(f)
    with open(REGISTRY, "w") as f:
        json.dump(FROZEN, f, indent=2)
    return FROZEN

def grade(job):
    path = os.path.join(STATE, f"sleeve-{job}-graded.jsonl")
    pnls = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    pnls.append(float(json.loads(line)["pnl"]))
                except Exception:
                    continue
    n = len(pnls)
    wins = sum(p for p in pnls if p > 0)
    losses = -sum(p for p in pnls if p < 0)
    pf = (wins / losses) if losses > 0 else (None if n == 0 else float("inf"))
    exp = (sum(pnls) / n) if n else None
    return n, exp, pf

CLOSED_ET = {"2026-12-25", "2027-01-01"}

def main():
    et_today = datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")
    if et_today in CLOSED_ET or os.environ.get("FOREX_HOLIDAY_GUARD_DATE") in CLOSED_ET:
        print(f"sleeve-stop-rule: closed session {et_today} ET, grading suppressed")
        return 0
    reg = load_registry()
    today = date.today()
    decision = date.fromisoformat(reg["decision_date"])
    days_left = (decision - today).days
    out = {"checked": today.isoformat(), "version": reg["version"],
           "decision_date": reg["decision_date"], "days_left": days_left,
           "sleeves": []}
    for s in reg["sleeves"]:
        n, exp, pf = grade(s["job"])
        due = n >= reg["sample_size"] or today >= decision
        if not due:
            verdict = "IN_PROGRESS"
        elif exp is not None and exp > 0 and pf is not None and pf >= 1.3:
            verdict = "PASS_GATE"
        else:
            verdict = "FLAG_FOR_PARKING"
        out["sleeves"].append({
            "job": s["job"], "name": s["name"], "graded": n,
            "needed": reg["sample_size"],
            "expectancy": exp, "profit_factor": pf, "verdict": verdict})
        print(f"#{s['job']} {s['name']}: graded {n}/{reg['sample_size']} "
              f"expectancy={exp} PF={pf} days_left={days_left} verdict={verdict}")
    with open(VERDICTS, "w") as f:
        json.dump(out, f, indent=2)
    flagged = [s for s in out["sleeves"] if s["verdict"] == "FLAG_FOR_PARKING"]
    if flagged:
        print("PARKING FLAG (approval required before parking):",
              [s["job"] for s in flagged])
    return 0

if __name__ == "__main__":
    sys.exit(main())
