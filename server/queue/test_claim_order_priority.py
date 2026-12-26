#!/usr/bin/env python3
"""C1 claim-order/priority/forex-floor/planner-inflow tests (2026-12-26).
Synthetic DBs only. Run: python3 test_claim_order_priority.py (queue dir)."""
import importlib.machinery, importlib.util, os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["CIOS_SPEC_GATE"] = "correct"
import cq, chores, priority_lane

fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

def memdb():
    c = sqlite3.connect(":memory:"); c.row_factory = sqlite3.Row
    c.executescript(cq.SCHEMA); return c

# 1. Claim order on synthetic DB: p1 first, forex first among p1,
#    even when p0 has morder=-20 and p1 was born at morder=999.
c = memdb()
def add(title, morder, priority, kind="code"):
    jid = cq.add_job(c, title, size="S", min_model="tiny", kind=kind,
                     morder=morder, priority=priority,
                     spec={"target": "a/b.py", "detail": "edit a/b.py Acceptance: x Evidence: y"},
                     gate="off")
    return jid
p0_neg = add("old negative morder job", -20, 0)
p1_doc = add("generic priority job", 999, 1)
sec    = add("security hardening job", 999, 1)
fx     = add("FOREX EDGE: new signal", 999, 1, kind="research")
p0     = add("normal job", 80, 0)
# flag-time restamp (the tool path used on live backlog)
for jid in (p1_doc, sec, fx):
    priority_lane.set_priority(c, jid, 1)
rows = c.execute(f"SELECT id,priority,morder FROM jobs WHERE state='pending' "
                 f"ORDER BY {cq.CLAIM_ORDER}").fetchall()
order = [r["id"] for r in rows]
check("forex first among p1", order[0] == fx)
check("security second", order[1] == sec)
check("generic p1 third (before p0 morder=-20)", order[2] == p1_doc)
check("p0 negative after all p1", order[3] == p0_neg and order[4] == p0)
m = {r["id"]: r["morder"] for r in rows}
check("forex morder=-15", m[fx] == -15)
check("security morder=-10", m[sec] == -10)
check("generic p1 morder=0 (not 999, no load/doc bypass)", m[p1_doc] == 0)

# 2. New forex job via add_job gets floor+priority automatically.
c2 = memdb()
jid = cq.add_job(c2, "FOREX swing sleeve test", size="S", min_model="tiny",
                 kind="research", morder=999,
                 spec={"target": "a/fx.py", "detail": "edit Acceptance: x Evidence: y"},
                 gate="off")
r = cq.get(c2, jid)
check("add_job forex morder=-15", r["morder"] == -15)
check("add_job forex priority=1", r.get("priority") == 1)
jid2 = cq.add_job(c2, "OTAN collector extension", size="S", min_model="tiny",
                  kind="code", morder=999,
                  spec={"target": "a/o.py", "detail": "edit Acceptance: x Evidence: y"},
                  gate="off")
check("add_job security morder=-10", cq.get(c2, jid2)["morder"] == -10)

# 3. chores.rank_ready preserves claim order (difficulty tiebreak only).
jobs = [
    {"id": 1, "priority": 0, "morder": -20, "min_model": "tiny", "size": "S", "attempts": 0, "title": "easy p0"},
    {"id": 2, "priority": 1, "morder": 0, "min_model": "mid", "size": "M", "attempts": 3, "title": "hard p1"},
    {"id": 3, "priority": 1, "morder": -15, "min_model": "mid", "size": "M", "attempts": 3, "title": "forex p1"},
]
ranked = chores.rank_ready(jobs, remotes_ok=True, available_tier="large")
check("rank_ready forex>p1>p0", [j["id"] for j in ranked] == [3, 2, 1])

# 4. Planner inflow decision + floor mix (load extensionless script).
spec = importlib.util.spec_from_file_location(
    "queue_planner", "/root/cios/bin/queue-planner",
    loader=importlib.machinery.SourceFileLoader("queue_planner", "/root/cios/bin/queue-planner"))
pl = importlib.util.module_from_spec(spec); spec.loader.exec_module(pl)
base = {"runnable": 1700, "landed_2h": 32, "measured_jpd": 89.0}
d = pl.inflow_decision(base, ready_for_pr=733, planner_created_today=0, per_run_cap=50)
check("planner pauses ready>400", d["paused"] and "ready-for-pr" in d["reason"])
d = pl.inflow_decision({**base, "landed_2h": 2}, ready_for_pr=100,
                       planner_created_today=0, per_run_cap=50)
check("planner pauses landing drought", d["paused"] and "drought" in d["reason"])
d = pl.inflow_decision(base, ready_for_pr=100, planner_created_today=0, per_run_cap=50)
check("planner open when healthy", not d["paused"] and d["daily_cap"] == 133 and d["limit"] == 50)
d = pl.inflow_decision(base, ready_for_pr=100, planner_created_today=130, per_run_cap=50)
check("inflow cap measured x1.5 binds", d["remaining"] == 3 and d["limit"] == 3)
d = pl.inflow_decision(base, ready_for_pr=100, planner_created_today=133, per_run_cap=50)
check("inflow budget spent pauses", d["paused"])
cands = ([{"title": f"krakenbot paper evolve {i}", "milestone": "KRAKEN"} for i in range(20)] +
         [{"title": f"language feature {i}", "milestone": "LANG"} for i in range(20)] +
         [{"title": "FOREX edge study", "milestone": "FOREX"},
          {"title": "security hardening audit", "milestone": "SEC"}])
ordered, stats = pl.order_candidates(cands, 10)
check("floor items first in planner mix",
      ordered[0]["title"].startswith("FOREX") and "security" in ordered[1]["title"])
k_n = sum(1 for it in ordered if pl.is_kraken_item(it) and not pl.is_floor_item(it))
check("kraken capped at half of remainder", k_n <= 4 and len(ordered) == 10)

print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
