#!/usr/bin/env python3
"""Priority lane for the CIOS dev queue.

Flags jobs without changing their state. Flagging (level>=1) also
restamps morder to the claim-order floor (2026-12-26): forex -15,
security -10, generic priority 0 -- so priority=1 can never again sit
at morder=999 sorting last in morder-ordered lanes.
A second cycle script claims only flagged jobs. Claim is an atomic
UPDATE ... WHERE state='pending' so the regular worker and this lane
cannot take the same job.

Usage:
  cq flag <id>              mark job priority=1
  cq flag --level N <id>    set priority to N (N>=1)
  cq flag --clear <id>      clear priority (same as cq unflag <id>)
  cq unflag <id>
  cq flag --list            list flagged jobs
  cq flag --pending         list flagged jobs that are still pending
"""
from __future__ import annotations

import argparse
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

HOME = Path(os.environ.get("HOME") or "/root")
QROOT = Path(os.environ.get("CIOS_QUEUE_ROOT") or (HOME / "cios/queue"))
DB = QROOT / "queue.db"


def now() -> float:
    return time.time()


def connect() -> sqlite3.Connection:
    c = sqlite3.connect(str(DB), timeout=30)
    c.execute("PRAGMA busy_timeout=30000")
    c.execute("PRAGMA synchronous=NORMAL")
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA busy_timeout=30000")
    ensure_priority_column(c)
    return c


def ensure_priority_column(c: sqlite3.Connection) -> None:
    cols = [r[1] for r in c.execute("PRAGMA table_info(jobs)")]
    if "priority" not in cols:
        c.execute("ALTER TABLE jobs ADD COLUMN priority INTEGER NOT NULL DEFAULT 0")
        c.commit()


def event(c: sqlite3.Connection, jid: int, msg: str) -> None:
    c.execute("INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)", (jid, now(), msg))


def get(c: sqlite3.Connection, jid: int):
    return c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()


_FOREX_RE = re.compile(r"forex|oanda|\bscalp\b", re.I)
_SECURITY_RE = re.compile(r"security|\botan\b|bughunt|sshd|dnsmasq|cve-\d", re.I)


def floor_for(title: str, kind: str = "") -> int:
    blob = f"{title or ''} {kind or ''}"
    if _FOREX_RE.search(blob):
        return -15
    if _SECURITY_RE.search(blob):
        return -10
    return 0


def set_priority(c: sqlite3.Connection, jid: int, level: int) -> str:
    row = get(c, jid)
    if row is None:
        raise SystemExit(f"no job #{jid}")
    level = int(level)
    if level < 0:
        raise SystemExit("priority level must be >= 0")
    old_morder = row["morder"] if row["morder"] is not None else 999
    # Floor restamp on flag (2026-12-26): never raise morder, only lower
    # it to the floor. Clearing priority leaves morder alone.
    new_morder = min(int(old_morder), floor_for(row["title"], row["kind"])) if level >= 1 else old_morder
    c.execute(
        "UPDATE jobs SET priority=?, morder=?, updated_at=? WHERE id=?",
        (level, new_morder, now(), jid),
    )
    event(c, jid, f"priority={level} morder={new_morder} (floor-restamp)")
    c.commit()
    return f"#{jid} priority={level} morder={new_morder} state={row['state']} {row['title']}"


def list_flagged(c: sqlite3.Connection, pending_only: bool = False) -> list:
    q = "SELECT * FROM jobs WHERE priority>0"
    if pending_only:
        q += " AND state='pending' AND paused=0"
    q += " ORDER BY priority DESC, morder, COALESCE(parent_id,id), seq, id"
    return list(c.execute(q))


def fmt(r) -> str:
    return (
        f"#{r['id']:<4} P{r['priority']} {r['state']:<27} {r['size']:<2} "
        f"{r['min_model']:<5} {r['kind']:<12} {r['title']}"
    )


def next_pending(c: sqlite3.Connection):
    t = now()
    rows = c.execute(
        "SELECT * FROM jobs WHERE state='pending' AND paused=0 "
        "AND priority>0 "
        "AND (next_try_at IS NULL OR next_try_at<=?) "
        "ORDER BY priority DESC, morder, COALESCE(parent_id,id), seq, id",
        (t,),
    ).fetchall()
    return rows


def claim_pending(c: sqlite3.Connection, jid: int) -> bool:
    """Atomically move a pending job to running. False if already taken."""
    if c.in_transaction:
        c.rollback()
    old = c.isolation_level
    try:
        c.isolation_level = "IMMEDIATE"
        # OPS-CLAIMCAP #10791: honor next_try_at backoff in direct
        # priority claims (next_pending already filtered it; the
        # --claim path did not, letting a cycling job re-claim
        # instantly 414x/6h) and cap claims per job per hour.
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
            event(c, jid, f"claim-cap: {recent} claims/1h, backoff 30m (#10791)")
            c.commit()
            return False
        cur = c.execute(
            "UPDATE jobs SET state=?, updated_at=? WHERE id=? AND state='pending' AND paused=0 AND priority>0 "
            "AND (next_try_at IS NULL OR next_try_at<=?)",
            ("running", now(), jid, now()),
        )
        if cur.rowcount != 1:
            c.rollback()
            return False
        event(c, jid, "state=running claimed-by=priority-lane")
        c.commit()
        return True
    finally:
        c.isolation_level = old


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cq flag", description="Flag or list priority-lane jobs")
    ap.add_argument("ids", nargs="*", type=int, help="job id(s)")
    ap.add_argument("--level", type=int, default=None, help="priority level (default 1; 0 clears)")
    ap.add_argument("--clear", action="store_true", help="clear priority (set to 0)")
    ap.add_argument("--list", action="store_true", help="list flagged jobs")
    ap.add_argument("--pending", action="store_true", help="list flagged pending jobs")
    ap.add_argument("--claim", type=int, default=None, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    if not DB.is_file():
        print(f"queue db not found: {DB}", file=sys.stderr)
        return 2

    c = connect()
    try:
        if args.claim is not None:
            ok = claim_pending(c, args.claim)
            print("claimed" if ok else "not-claimed")
            return 0 if ok else 1
        if args.list or args.pending:
            rows = list_flagged(c, pending_only=args.pending)
            if not rows:
                print("no priority jobs" + (" pending" if args.pending else ""))
                return 0
            for r in rows:
                print(fmt(r))
            return 0
        if args.clear:
            level = 0
        elif args.level is None:
            level = 1
        else:
            level = args.level
        if not args.ids:
            ap.print_help()
            return 2
        for jid in args.ids:
            print(set_priority(c, jid, level))
        return 0
    finally:
        c.close()


if __name__ == "__main__":
    # Allow: python3 priority_lane.py flag 123
    #        python3 priority_lane.py unflag 123
    #        python3 priority_lane.py --list
    argv = sys.argv[1:]
    if argv and argv[0] == "flag":
        argv = argv[1:]
    elif argv and argv[0] == "unflag":
        argv = ["--clear"] + argv[1:]
    sys.exit(main(argv))
