#!/usr/bin/env python3
"""Atomic general claim for CIOS queue workers (three-worker plan, 2026-11-30).

One worker = one lock + one claim at a time. The claim is a single SQLite
transaction (BEGIN IMMEDIATE + UPDATE ... WHERE state='pending',
rowcount==1) so exactly one worker can take a job, even when three workers
and the mesh coordinator ask at the same instant. Mirrors
priority_lane.claim_pending, but for any ready job (not only flagged ones),
using the same readiness rules as worker.ready_jobs: pending, not paused,
due, deps done, not ask-Ariel-held, not kbot-selfdev, min_model tier <=
worker tier.

Usage:
  claim_next.py --worker NAME [--tier tiny|mid|large]   claim next ready job
  claim_next.py --worker NAME --job ID [--tier TIER]    claim that job if ready
Prints "claimed <id>" (exit 0) or "not-claimed" / "none" (exit 1).
Before claiming, the top ready candidate must pass the pre-claim
load-guard check (paused / global backoff / cios-load-guard,
priority-aware, 2026-12-05); a refusal prints "pre-claim
load-guard skip: ..." (or "pre-claim skip: ...") and claims nothing,
so lanes never pay claim+worktree-prepare for work the worker
would immediately release.
Never prints secrets. Never touches trading state.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cq  # noqa: E402

QROOT = Path(__file__).resolve().parent
DB = QROOT / "queue.db"
RANKS = {"tiny": 0, "mid": 1, "large": 2}
GUARD_PATH = QROOT.parent / "bin" / "cios-load-guard"
_guard_mod_cache = None
_guard_mod_loaded = False


def _guard_mod():
    """Load cios-load-guard as a module (cached). None if unavailable.

    Pre-claim checks fail OPEN when the guard cannot be loaded: the
    worker's post-claim guard remains the backstop, and a broken
    guard file must not wedge the whole queue."""
    global _guard_mod_cache, _guard_mod_loaded
    if _guard_mod_loaded:
        return _guard_mod_cache
    _guard_mod_loaded = True
    try:
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader("cios_load_guard_claim", str(GUARD_PATH))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        _guard_mod_cache = mod
    except Exception:
        _guard_mod_cache = None
    return _guard_mod_cache


def now() -> float:
    return time.time()


def connect() -> sqlite3.Connection:
    c = sqlite3.connect(str(DB), timeout=30)
    c.execute("PRAGMA busy_timeout=30000")
    c.execute("PRAGMA synchronous=NORMAL")
    c.row_factory = sqlite3.Row
    return c


def _worktree_busy(jid: int) -> bool:
    """True if another process still holds work/.lock-job-<id>.

    Claiming such a job makes cios-job-worker die in job_worktree.setup
    ("in use by another worker") and the job loops claim->release
    (claim churn, 2026-12-05). Probe with a non-blocking flock on a
    fresh fd; the probe lock is released by closing the fd."""
    import fcntl
    lock = QROOT / "work" / f".lock-job-{int(jid)}"
    try:
        lf = open(lock, "a+")
    except OSError:
        return False
    try:
        fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lf.close()
        return True
    lf.close()
    return False



_doc_gate_cache = None


def doc_gate_closed(c) -> bool:
    """True when >=3 jobs sit in review: doc drafting pauses (the
    worker.py doc gate). Evaluated once per process (claim_next is
    one-shot) so is_ready can filter doc candidates at selection
    time instead of claiming them and bouncing off run_one's
    post-claim check -- 178 skipped-reviews cycles in 2h on
    2026-12-05, each paying worktree clone+clean. Fails open on
    error; the worker's post-claim check remains the backstop."""
    global _doc_gate_cache
    if _doc_gate_cache is None:
        try:
            import time as _t
            n = c.execute(
                "SELECT COUNT(*) FROM jobs j WHERE j.state='review' AND "
                "(SELECT MAX(ts) FROM events e WHERE e.job_id=j.id) < ?",
                (_t.time() - 6*3600,),
            ).fetchone()[0]
            _doc_gate_cache = n >= 25
        except Exception:
            _doc_gate_cache = False
    return _doc_gate_cache

def is_ready(c: sqlite3.Connection, row, tier: str) -> bool:
    """Same readiness rules as worker.ready_jobs (minus tier selection)."""
    if row["state"] != "pending" or row["paused"]:
        return False
    if _worktree_busy(row["id"]):
        return False
    nxt = row["next_try_at"]
    if nxt is not None and nxt > now():
        return False
    if cq.is_ask_ariel(row):
        return False
    if (row["kind"] or "") == "kbot-selfdev":
        return False
    if (row["kind"] or "") == "doc" and (row["morder"] or 0) >= 0 and doc_gate_closed(c):
        return False  # doc gate at selection: never claim what run_one would bounce
    if RANKS.get(row["min_model"] or "tiny", 0) > RANKS.get(tier or "tiny", 0):
        return False
    return cq.deps_done(c, row)


def preclaim_check(c: sqlite3.Connection, row) -> tuple:
    """Pre-claim load-guard check for one ready candidate (2026-12-05).

    Returns (True, "") to claim, or (False, msg) to skip this cycle
    WITHOUT claiming. Mirrors the worker's post-claim predicate so a
    claim is never issued for work the worker would immediately
    release: queue paused and the global next_cycle_at backoff block
    every claim (the worker returns without running, stranding a
    claimed job in 'running'); the load guard blocks non-priority
    candidates (morder>=0) on any raw guard reason, while priority
    candidates (morder<0) keep Adam's 2026-12-03 bypass and are
    blocked only below the 100 MB MemAvailable floor. Evaluating the
    guard against THIS candidate (not "any priority job pending")
    closes the masking hole where an unrelated priority job let a
    lane claim non-priority work under load that the worker then
    released. Guard load/eval failure fails open; the worker's
    post-claim check stays as backstop."""
    try:
        if cq.meta_get(c, "paused", "0") == "1":
            return False, "pre-claim skip: queue paused"
        nxt = float(cq.meta_get(c, "next_cycle_at", "0") or 0)
        if nxt > now():
            return False, ("pre-claim skip: global backoff until "
                           + time.strftime("%Y-%m-%d %H:%M %Z", time.localtime(nxt)))
    except Exception:
        pass  # meta unreadable: fall through to the guard; worker backstop applies
    mod = _guard_mod()
    if mod is None:
        return True, ""
    try:
        cap = mod.capacity(apply_priority_bypass=False)
        ok, why = mod.preclaim_ok(row["morder"] or 0, cap=cap)
    except Exception:
        return True, ""  # fail open; worker post-claim guard is the backstop
    if ok:
        return True, ""
    return False, "pre-claim load-guard skip: " + why


def claim(c: sqlite3.Connection, jid: int, worker: str) -> bool:
    """Atomically move a pending job to running. False if already taken."""
    # OPS-CLAIMCAP #10791: per-job claim cap + backoff honored in
    # the atomic UPDATE itself, not only in is_ready.
    recent = c.execute(
        "SELECT COUNT(*) FROM events WHERE job_id=? AND ts>? "
        "AND msg LIKE 'state=running claimed-by%'",
        (jid, now() - 3600),
    ).fetchone()[0]
    if recent >= 12:
        c.execute(
            "UPDATE jobs SET next_try_at=?, updated_at=? WHERE id=? AND state='pending'",
            (now() + 1800, now(), jid),
        )
        c.execute(
            "INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)",
            (jid, now(), f"claim-cap: {recent} claims/1h, backoff 30m (#10791)"),
        )
        return False
    cur = c.execute(
        "UPDATE jobs SET state=?, updated_at=? WHERE id=? AND state='pending' AND paused=0 "
        "AND (next_try_at IS NULL OR next_try_at<=?)",
        ("running", now(), jid, now()),
    )
    if cur.rowcount != 1:
        return False
    c.execute(
        "INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)",
        (jid, now(), f"state=running claimed-by={worker}"),
    )
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="claim_next", description="Atomically claim one ready queue job")
    ap.add_argument("--worker", required=True, help="claiming worker name, e.g. worker-b")
    ap.add_argument("--tier", default="tiny", choices=list(RANKS))
    ap.add_argument("--job", type=int, default=None, help="claim this specific job if ready")
    args = ap.parse_args(argv)

    if not DB.is_file():
        print(f"queue db not found: {DB}", file=sys.stderr)
        return 2

    c = connect()
    try:
        # Selection + pre-claim guard run WITHOUT the write lock
        # (2026-12-11 stall fix): preclaim_check -> guard.capacity()
        # shells out for ~4s, and holding BEGIN IMMEDIATE across it
        # made every claimer queue behind every other claimer's guard
        # evaluation until busy_timeout expired -- 74 min with zero
        # landings. The write transaction now covers only the final
        # conditional UPDATE; atomicity is preserved by claim()'s
        # WHERE state='pending' + rowcount check, with readiness
        # re-verified on the fresh row inside the short transaction.
        c.isolation_level = None

        def _begin_immediate(budget_s=30.0):
            deadline = time.time() + budget_s
            delay = 0.2
            while True:
                try:
                    c.execute("BEGIN IMMEDIATE")
                    return
                except sqlite3.OperationalError as e:
                    m = str(e).lower()
                    if ("locked" not in m and "busy" not in m) or time.time() >= deadline:
                        raise
                    time.sleep(delay)
                    delay = min(delay * 1.6, 2.0)

        def _try_claim(jid):
            """Short write txn: re-verify + conditional claim. True if claimed."""
            _begin_immediate()
            try:
                row = c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
                if row is None or not is_ready(c, row, args.tier):
                    c.rollback()
                    return False
                # Cheap in-txn re-check of the meta gates preclaim_check
                # evaluated outside (paused / global backoff may have
                # flipped during the guard's subprocess calls).
                if cq.meta_get(c, "paused", "0") == "1":
                    c.rollback()
                    return False
                if float(cq.meta_get(c, "next_cycle_at", "0") or 0) > now():
                    c.rollback()
                    return False
                if claim(c, jid, args.worker):
                    c.commit()
                    return True
                c.rollback()
                return False
            except Exception:
                c.rollback()
                raise

        if args.job is not None:
            row = c.execute("SELECT * FROM jobs WHERE id=?", (args.job,)).fetchone()
            if row is None:
                print(f"no job #{args.job}")
                return 1
            if not is_ready(c, row, args.tier):
                print(f"not-claimed #{args.job} state={row['state']}")
                return 1
            _ok, _msg = preclaim_check(c, row)
            if not _ok:
                print(_msg)
                return 1
            if _try_claim(args.job):
                print(f"claimed {args.job}")
                return 0
            print(f"not-claimed #{args.job}")
            return 1
        # Filter tier/kind in SQL and page 200 at a time (2026-12-20):
        # SELECT * over ~2,300 pending rows + per-row deps scans made
        # every lane burn seconds of CPU per claim; ~20 lanes = spin.
        tiers = [t for t, r in RANKS.items() if r <= RANKS[args.tier]]
        marks = ",".join("?" * len(tiers))
        shortlist = []
        offset = 0
        while len(shortlist) < 5:
            candidates = c.execute(
                "SELECT id,parent_id,seq,morder,priority,title,min_model,kind,state,deps,spec,paused,next_try_at "
                "FROM jobs WHERE state='pending' AND paused=0 "
                "AND (next_try_at IS NULL OR next_try_at<=?) "
                f"AND COALESCE(min_model,'tiny') IN ({marks}) "
                "AND COALESCE(kind,'')!='kbot-selfdev' "
                "ORDER BY priority DESC, morder, COALESCE(parent_id,id), seq, id LIMIT 200 OFFSET ?",
                (now(), *tiers, offset),
            ).fetchall()
            if not candidates:
                break
            offset += len(candidates)
            for row in candidates:
                if is_ready(c, row, args.tier):
                    shortlist.append(row)
                    if len(shortlist) >= 5:
                        break
        if not shortlist:
            print("none")
            return 1
        # Pre-claim load-guard check on the top ready candidate
        # (2026-12-05): never claim work the worker's post-claim
        # guard would immediately release. Candidates are ordered
        # by morder, so if the top ready candidate is blocked, no
        # later candidate can pass either (claim order is priority
        # DESC, morder ASC since 2026-12-26; a ready priority/forex
        # candidate is always the top one).
        _ok, _msg = preclaim_check(c, shortlist[0])
        if not _ok:
            print(_msg)
            return 1
        for row in shortlist:
            if _try_claim(row["id"]):
                print(f"claimed {row['id']}")
                return 0
        print("none")
        return 1
    finally:
        c.close()


if __name__ == "__main__":
    sys.exit(main())
