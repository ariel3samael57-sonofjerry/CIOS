#!/usr/bin/env python3
"""CIOS decision watchdog: deterministic guardrails against bad system decisions.
No LLM in loop. Reads queue.db read-only; acts only via cq/priority_lane CLIs.
Every decision appended to decision-ledger.jsonl; repeats consolidate, never re-alert same signature."""
import json, os, sqlite3, subprocess, sys, time, collections
from pathlib import Path

DB = os.environ.get("DQ_DB", "/root/cios/queue/queue.db")
STATE = Path(os.environ.get("DQ_STATE", "/root/cios/state/decision-watchdog.json"))
LEDGER = Path(os.environ.get("DQ_LEDGER", "/root/cios/state/decision-ledger.jsonl"))
ALERT = Path(os.environ.get("DQ_ALERT", "/root/cios/state/decision-alert.json"))
FLOW = Path(os.environ.get("DQ_FLOW", "/root/cios/state/queue-flow-watch.json"))
USAGE = Path(os.environ.get("DQ_USAGE", "/root/cios/state/model-usage.json"))
DRY = os.environ.get("DQ_DRY", "") == "1"
FORMAT_PATTERNS = ("diff does not apply", "already exists", "already present", "No valid patches")
TH = {"blocked_age_h": 24, "ready_pr_max": 400, "ready_pr_age_d": 7,
      "dup_group_min": 4, "drought_landed_2h": 5, "drought_runnable_min": 100}

def load(p, d):
    try: return json.loads(Path(p).read_text())
    except Exception: return d

def main():
    now = time.time()
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); db.row_factory = sqlite3.Row
    prev = load(STATE, {"seen": {}, "rule_counts": {}})
    seen, findings, actions = prev.get("seen", {}), [], []

    def fire(rule, key, evidence, action=None):
        sig = f"{rule}:{key}"
        is_new = sig not in seen
        seen[sig] = {"first": seen.get(sig, {}).get("first", now), "last": now,
                     "count": seen.get(sig, {}).get("count", 0) + 1}
        findings.append({"rule": rule, "key": str(key), "new": is_new, "evidence": evidence})
        if action and is_new:
            actions.append({"rule": rule, "key": str(key), **action})

    blocked = db.execute("SELECT id,attempts,priority,updated_at,result FROM jobs WHERE state='blocked-needs-bigger-model'").fetchall()
    for r in blocked:
        if r["attempts"] == 0:
            fire("R1-zero-attempt-blocked", r["id"], {"priority": r["priority"], "age_h": round((now-r["updated_at"])/3600,1)},
                 {"action": "flag-decompose-or-retier", "why": "blocked without ever being tried; tier was a guess"})
        if now - r["updated_at"] > TH["blocked_age_h"]*3600:
            fire("R2-blocked-aging", r["id"], {"age_h": round((now-r["updated_at"])/3600,1), "priority": r["priority"]},
                 {"action": "flag-decompose", "why": "blocked >24h with no backend path"})
        res = r["result"] or ""
        if any(p in res for p in FORMAT_PATTERNS):
            fire("R3-format-failure-escalated", r["id"], {"pattern": next(p for p in FORMAT_PATTERNS if p in res)},
                 {"action": "flag-respec-edit-existing", "why": "format failure, not reasoning; bigger model fails identically"})

    orphans = db.execute("""SELECT c.id FROM jobs c JOIN jobs p ON c.parent_id=p.id
        WHERE p.priority=1 AND c.priority=0 AND c.state IN ('pending','running')""").fetchall()
    for r in orphans:
        act = {"action": "reflag-priority", "cmd": f"python3 /root/cios/queue/priority_lane.py flag {r['id']}"}
        fire("R4-priority-orphan", r["id"], {}, act)
        if not DRY and findings[-1]["new"]:
            p = subprocess.run(["python3", "/root/cios/queue/priority_lane.py", "flag", str(r["id"])],
                               capture_output=True, text=True, timeout=60)
            act["rc"] = p.returncode; act["out"] = (p.stdout + p.stderr).strip()[:200]

    tg = collections.Counter()
    for (spec,) in db.execute("SELECT spec FROM jobs WHERE state='pending'"):
        try: t = json.loads(spec).get("target", "")
        except Exception: t = ""
        if t: tg[t] += 1
    for t, n in tg.items():
        if n >= TH["dup_group_min"]:
            fire("R5-duplicate-target", t, {"pending_jobs": n},
                 {"action": "flag-dedupe-before-claim", "why": f"{n} pending jobs target same path"})

    rfp = db.execute("SELECT count(*) n, min(updated_at) oldest FROM jobs WHERE state='ready-for-pr'").fetchone()
    # PR-row metrics (2026-12-26 pacer repair): ready rows + oldest age +
    # quarantined count, so a dead pacer / quarantine pileup is visible
    # even when the job count alone looks stable.
    try:
        _rr = db.execute("SELECT count(*) n, min(queued_at) oldest FROM ready_for_pr WHERE status='ready'").fetchone()
        _q = db.execute("SELECT count(*) n FROM ready_for_pr WHERE status='quarantined'").fetchone()["n"]
        pr_rows = {"ready_rows": _rr["n"], "quarantined_rows": _q,
                   "oldest_ready_row_d": round((now-_rr["oldest"])/86400,1) if _rr["oldest"] else None}
    except Exception:
        pr_rows = {"ready_rows": None, "quarantined_rows": None, "oldest_ready_row_d": None}
    if rfp["n"] > TH["ready_pr_max"]:
        fire("R6-ready-pr-pileup", "queue", {"count": rfp["n"], "oldest_d": round((now-rfp["oldest"])/86400,1) if rfp["oldest"] else None, **pr_rows},
             {"action": "escalate-pr-drain", "why": "solved work not landing; merge path is bottleneck"})

    flow = load(FLOW, {})
    if flow.get("runnable", 0) >= TH["drought_runnable_min"] and flow.get("landed_2h", 99) < TH["drought_landed_2h"]:
        fire("R7-landing-drought", "queue", {"runnable": flow["runnable"], "landed_2h": flow.get("landed_2h"),
             "landed_24h": flow.get("landed_24h")},
             {"action": "escalate-backend-check", "why": "work exists, landings stalled; check caps/benching before queueing more"})

    usage = load(USAGE, {})
    # backend benched/exhausted while jobs wait on its tier
    waiting_large = sum(1 for r in blocked)
    benched = [k for k, v in usage.items() if isinstance(v, dict) and (v.get("benched") or v.get("exhausted"))]
    if waiting_large and benched:
        fire("R8-backend-benched-jobs-waiting", ",".join(sorted(benched)),
             {"blocked_jobs": waiting_large, "benched": benched},
             {"action": "flag-decompose-dont-wait", "why": "jobs waiting on unavailable backend; decompose to available tiers"})


    # R9 floor invariant: forex morder<=-15, security morder<=-10, p1 must not sit at morder 999
    for r in db.execute("SELECT id,title,morder,priority,updated_at FROM jobs WHERE state='pending'"):
        t=(r["title"] or "").lower(); age_h=(now-r["updated_at"])/3600
        if age_h<=1: continue
        if any(k in t for k in ("forex","oanda","scalp")) and r["morder"]>-15:
            fire("R9-forex-floor-violated", r["id"], {"morder":r["morder"],"age_h":round(age_h,1)},
                 {"action":"flag-restamp-morder--15","why":"forex top-priority floor not honored in claim order"})
        elif r["priority"]==1 and r["morder"]>=999:
            fire("R9-p1-sorted-last", r["id"], {"morder":r["morder"],"age_h":round(age_h,1)},
                 {"action":"flag-claim-order-ignores-priority","why":"normal lanes order by morder only; p1/999 sorts last"})
    p1 = db.execute("SELECT count(*) n FROM jobs WHERE state='pending' AND priority=1").fetchone()["n"]
    if p1>50:
        fire("R10-priority-inflation","queue",{"p1_pending":p1},
             {"action":"escalate-priority-dilution","why":"p1 backlog beyond lane capacity; priority stops meaning priority"})
    empty_t = 0
    for (spec,kind) in db.execute("SELECT spec,kind FROM jobs WHERE state='pending' AND kind IN ('code','ops')"):
        try: t=json.loads(spec).get("target","")
        except Exception: t=""
        if not t: empty_t+=1
    if empty_t>0:
        fire("R11-empty-target-code-ops","queue",{"count":empty_t},
             {"action":"flag-no-dedupe-key","why":"empty spec.target makes duplicate detection impossible"})
    for r in db.execute("SELECT id,attempts FROM jobs WHERE state='pending' AND attempts>=8"):
        fire("R12-retry-burn", r["id"], {"attempts":r["attempts"]},
             {"action":"flag-pause-and-review","why":"retry burn without progress; needs re-spec not another attempt"})


    # R13 false-done: ops/security done on merge template without live-proof words (last 7d)
    for r in db.execute("SELECT id,kind,result FROM jobs WHERE state='done' AND updated_at>? AND (kind='ops' OR title LIKE '%SEC-%')", (now-7*86400,)):
        res=(r["result"] or "").lower()
        if "squash-merged" in res and not any(w in res for w in ("live","deploy","systemctl","exit 0","sha256","proof")):
            fire("R13-merge-only-done", r["id"], {"kind":r["kind"]},
                 {"action":"flag-unproven-done","why":"ops/security closed on merge alone, no live proof recorded"})

    # R13-ext (C4): merged-unproven pileup + grandfathered unproven done count
    mu = db.execute("SELECT count(*) n FROM jobs WHERE state='merged-unproven'").fetchone()["n"]
    if mu:
        fire("R13-merged-unproven", "queue", {"count": mu},
             {"action": "flag-record-proof-or-waiver", "why": "merged without live-proof evidence; close via cq done --proof/--waiver"})
    dp = db.execute("""SELECT count(DISTINCT p.id) n FROM jobs p JOIN jobs ch ON ch.parent_id=p.id
        WHERE p.state='done' AND ch.state NOT IN ('done','retired','superseded')""").fetchone()["n"]
    if dp:
        fire("R13-done-parent-open-children", "queue", {"parents": dp},
             {"action": "flag-grandfathered-rollup-debt", "why": "pre-gate parents closed with children not done; forward rollup is proof-gated"})
    # R14 recurrence: >=3 same-target repair jobs in 72h (breaker should pause 3rd)
    import re as _re
    groups = {}
    for r in db.execute("SELECT id,title,spec,paused FROM jobs WHERE created_at>?", (now-72*3600,)):
        if not _re.search(r"repair|requeue|false[- ]done", r["title"] or "", _re.I):
            continue
        try: tgt = (json.loads(r["spec"] or "{}").get("target") or "").lower()
        except Exception: tgt = ""
        if tgt: groups.setdefault(tgt, []).append(r["id"])
    for tgt, ids in groups.items():
        if len(ids) >= 3:
            fire("R14-recurrence-same-route", tgt, {"repairs_72h": len(ids), "ids": ids[-5:]},
                 {"action": "flag-decompose-or-different-route", "why": "same-cause repair repeated; breaker pauses 3rd"})
    # R15 hidden review queue SLA (#17285): count, oldest, >48h breaches
    rv = db.execute("""SELECT count(*) n, min(created_at) oldest,
        sum(CASE WHEN created_at<? THEN 1 ELSE 0 END) breach
        FROM jobs WHERE state IN ('review','needs-review')""", (now-48*3600,)).fetchone()
    if rv["n"]:
        fire("R15-review-queue", "queue",
             {"count": rv["n"], "sla_breach_48h": rv["breach"] or 0,
              "oldest_age_h": round((now-rv["oldest"])/3600,1) if rv["oldest"] else None},
             {"action": "flag-review-triage-oldest-first", "why": "review state had no owner/SLA; drain oldest-first, re-verify stale"})
    for r in db.execute("""SELECT id,kind,created_at FROM jobs
        WHERE state IN ('review','needs-review') AND created_at<? ORDER BY created_at LIMIT 20""",
        (now-48*3600,)):
        fire("R15-review-sla-breach", r["id"],
             {"kind": r["kind"], "age_h": round((now-r["created_at"])/3600,1)},
             {"action": "flag-review-reverify", "why": "in review >48h with no owner"})

    # prune seen signatures no longer firing (resolved) -> recurrence measurable
    live_sigs = {f"{f['rule']}:{f['key']}" for f in findings}
    resolved = [s for s in seen if s not in live_sigs]
    for s in resolved: del seen[s]

    counts = collections.Counter(f["rule"] for f in findings)
    new_counts = collections.Counter(f["rule"] for f in findings if f["new"])
    rule_counts = prev.get("rule_counts", {})
    for k, v in new_counts.items(): rule_counts[k] = rule_counts.get(k, 0) + v

    entry = {"ts": now, "dry": DRY, "findings": dict(counts), "new": dict(new_counts),
             "resolved_since_last": len(resolved), "actions": actions,
             "blocked_total": len(blocked), "ready_for_pr": rfp["n"], **pr_rows}
    if not DRY:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with LEDGER.open("a") as fh: fh.write(json.dumps(entry) + "\n")
        STATE.write_text(json.dumps({"seen": seen, "rule_counts": rule_counts, "last_run": now}, indent=1))
        ALERT.write_text(json.dumps({"updated": now, "summary": dict(counts), "new_since_last": dict(new_counts),
            "actions_taken": actions, "resolved_since_last": len(resolved),
            "note": "one consolidated record; repeats update counts, only new signatures are new"}, indent=1))
    print(json.dumps(entry, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
