#!/usr/bin/env python3
"""Tests for cq retire/supersede (2026-12-26): terminal non-landed states,
excluded from done/landed counts, supersede link + dep repoint, idempotent.
Run: python3 test_cq_retire.py   (temp DB only, never the live queue)"""
import json, os, sqlite3, sys, tempfile, time
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="cq-retire-test-")
os.environ["CIOS_QUEUE_ROOT"] = _tmp
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cq  # noqa: E402

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" {extra}" if extra and not cond else ""))
    if not cond:
        fails.append(name)

def mk(c, title, state="pending", deps=None, parent_id=None, paused=0, kind="doc"):
    t = time.time()
    cur = c.execute(
        "INSERT INTO jobs(parent_id,seq,milestone,morder,title,slug,size,min_model,"
        "kind,state,deps,spec,paused,attempts,created_at,updated_at) "
        "VALUES(?,0,'M0',999,?,?,'S','tiny',?,?,?,?,?,0,?,?)",
        (parent_id, title, cq.slugify(title), kind, state,
         json.dumps(deps or []), "{}", paused, t, t))
    return cur.lastrowid

# --- migration: pre-retire schema DB gains the columns via cq.db() ---
old = Path(_tmp) / "queue.db"
raw = sqlite3.connect(old)
raw.execute("CREATE TABLE jobs(id INTEGER PRIMARY KEY, parent_id INTEGER, seq INTEGER DEFAULT 0,"
            " milestone TEXT, morder INTEGER DEFAULT 0, title TEXT, slug TEXT, size TEXT,"
            " min_model TEXT, kind TEXT, state TEXT DEFAULT 'pending', deps TEXT DEFAULT '[]',"
            " spec TEXT DEFAULT '{}', paused INTEGER DEFAULT 0, attempts INTEGER DEFAULT 0,"
            " next_try_at REAL DEFAULT 0, branch TEXT, pr_url TEXT, pr_number INTEGER,"
            " log_dir TEXT, result TEXT, created_at REAL, updated_at REAL,"
            " priority INTEGER DEFAULT 0)")
raw.commit(); raw.close()
c = cq.db()
cols = {r[1] for r in c.execute("PRAGMA table_info(jobs)")}
check("migration adds retire_reason+superseded_by",
      {"retire_reason", "superseded_by"} <= cols)

with c:
    keeper = mk(c, "keeper job")
    dup = mk(c, "duplicate job", paused=1)
    dep = mk(c, "dependent job", deps=[dup])
    garbage = mk(c, "truncated garbage", paused=1)
    falsedone = mk(c, "retired as done", state="done")
    cq.event(c, falsedone, "state=done result=marked done by hand")
    running = mk(c, "running job", state="running")

    # retire: reason recorded, paused cleared, terminal
    st = cq.retire_job(c, garbage, "truncated garbage, empty target")
    r = cq.get(c, garbage)
    check("retire -> retired", st == "retired" and r["state"] == "retired")
    check("retire reason field", r["retire_reason"] == "truncated garbage, empty target")
    check("retire clears paused", r["paused"] == 0)
    check("retire result names reason", "truncated garbage" in (r["result"] or ""))

    # idempotent: same call again, no duplicate event
    n_ev = c.execute("SELECT COUNT(*) FROM events WHERE job_id=?", (garbage,)).fetchone()[0]
    st2 = cq.retire_job(c, garbage, "truncated garbage, empty target")
    n_ev2 = c.execute("SELECT COUNT(*) FROM events WHERE job_id=?", (garbage,)).fetchone()[0]
    check("retire idempotent", st2 == "retired" and n_ev == n_ev2)

    # supersede: link recorded, dependent repointed to keeper
    st = cq.retire_job(c, dup, "exact duplicate of keeper", superseded_by=keeper)
    r = cq.get(c, dup)
    check("supersede -> superseded", st == "superseded" and r["state"] == "superseded")
    check("supersede link", r["superseded_by"] == keeper)
    check("dependent repointed to keeper",
          json.loads(cq.get(c, dep)["deps"]) == [keeper])
    check("deps not done while keeper pending",
          not cq.deps_done(c, cq.get(c, dep)))
    st3 = cq.retire_job(c, dup, "exact duplicate of keeper", superseded_by=keeper)
    check("supersede idempotent", st3 == "superseded")

    # false-done correction: done -> retired leaves done count
    done_before = c.execute("SELECT COUNT(*) FROM jobs WHERE state='done'").fetchone()[0]
    cq.retire_job(c, falsedone, "retirement manifest 2026-12-26; not landed")
    done_after = c.execute("SELECT COUNT(*) FROM jobs WHERE state='done'").fetchone()[0]
    check("done->retired excluded from done count", done_after == done_before - 1)
    # landed-by-events query shape used by queue-flow-watch/board summary
    landed = c.execute(
        "SELECT COUNT(DISTINCT e.job_id) FROM events e JOIN jobs j ON j.id=e.job_id "
        "WHERE j.state NOT IN ('retired','superseded') "
        "AND (e.msg LIKE 'state=ready-for-pr%' OR e.msg LIKE 'state=done%')").fetchone()[0]
    check("landed-events count excludes retired false-done", landed == 0, f"landed={landed}")

    # guards: running, self-supersede, retired keeper, empty reason, missing
    for name, fn in [
        ("running refused", lambda: cq.retire_job(c, running, "x")),
        ("self-supersede refused", lambda: cq.retire_job(c, keeper, "x", superseded_by=keeper)),
        ("retired keeper refused", lambda: cq.retire_job(c, keeper, "x", superseded_by=garbage)),
        ("empty reason refused", lambda: cq.retire_job(c, keeper, "  ")),
        ("missing job refused", lambda: cq.retire_job(c, 999999, "x")),
        ("terminal change refused", lambda: cq.retire_job(c, dup, "x")),
        ("retry retired refused", lambda: cq.retry_job(c, garbage)),
        ("set_state resurrect refused", lambda: cq.set_state(c, garbage, "done", result="proof: x")),
        ("set_state into retired refused", lambda: cq.set_state(c, keeper, "retired")),
    ]:
        try:
            fn(); check(name, False, "no exception")
        except ValueError:
            check(name, True)

    # deps on retired satisfied; superseded dep satisfied only via keeper
    dep2 = mk(c, "dep on retired", deps=[garbage])
    check("dep on retired satisfied", cq.deps_done(c, cq.get(c, dep2)))
    dep3 = mk(c, "dep on superseded (post-hoc)", deps=[dup])
    check("dep on superseded waits for keeper", not cq.deps_done(c, cq.get(c, dep3)))
    cq.set_state(c, keeper, "done", result="proof: verified live")
    check("dep on superseded satisfied once keeper done",
          cq.deps_done(c, cq.get(c, dep3)))

    # rollup: split parent, one done + one retired child -> done;
    # all-retired children -> parent retired, never done
    p1 = mk(c, "split parent mixed", state="split", kind="doc")
    mk(c, "child done", state="done", parent_id=p1)
    ch = mk(c, "child retired", parent_id=p1)
    cq.retire_job(c, ch, "duplicate child")
    p2 = mk(c, "split parent all retired", state="split", kind="doc")
    ch2 = mk(c, "only child", parent_id=p2)
    cq.retire_job(c, ch2, "garbage child")
    cq.rollup(c)
    check("rollup mixed children -> done", cq.get(c, p1)["state"] == "done")
    check("rollup all-retired children -> retired",
          cq.get(c, p2)["state"] == "retired")

    # watchdog metrics see retired/superseded, open-children excludes them
    wm = cq.watchdog_metrics(c)
    check("watchdog retired count", wm["retired"] >= 3, str(wm))
    check("watchdog superseded count", wm["superseded"] == 1, str(wm))
    check("watchdog done-parent open children excludes retired",
          wm["done_parents_open_children"] == 0, str(wm))

# CLI surface
check("retired/superseded in STATES", "retired" in cq.STATES and "superseded" in cq.STATES)
try:
    cq.main(["retire", str(garbage), "--reason", "again"])
    check("CLI retire idempotent exit ok", True)
except SystemExit as e:
    check("CLI retire idempotent exit ok", e.code in (0, None), f"exit={e.code}")

print(f"\n{'ALL PASS' if not fails else 'FAILURES: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
