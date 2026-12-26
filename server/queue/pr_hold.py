#!/usr/bin/env python3
"""Hold GitHub PR create/merge and CI-triggering pushes until pr_hold_until.

Config in ~/cios/queue/config.ini:

    [github]
    pr_hold_until = 2026-12-01
    pr_resume_max_per_day = 5

The hold is active while now < that date at 00:00 America/New_York.
While held, jobs still run and are committed to local branches; this
module records them in queue.db (table ready_for_pr) and, for queue
jobs, jobs.state = ready-for-pr. Nothing is pushed, no PR is opened,
and no PR is merged or closed. Lang-sync and Drive sync may continue;
only GitHub push/PR/merge steps are skipped.

On or after the date, resume_batch() opens at most pr_resume_max_per_day
PRs per Eastern day from the ready queue, and merge_green() squash-merges
those PRs when GitHub Actions is green. Already-open PRs are left as-is
during the hold (not closed, not merged).

CLI:
  pr_hold.py --held              exit 0 if the hold is active, else 1
  pr_hold.py --status            print a one-line status
  pr_hold.py --queue [options]   record a ready-for-PR item
  pr_hold.py --resume            open a day's batch (no-op while held)
  pr_hold.py --merge             merge green queued PRs (no-op while held)
  pr_hold.py --reconcile         reconcile ready_for_pr open statuses vs GitHub
                                 (merged->merged, closed->closed, open->pr-opened;
                                 writes state file, alert file if |delta|>threshold)
"""
from __future__ import annotations

import argparse
import configparser
import fcntl
import json
import os
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
HOME = Path.home()
QROOT = Path(os.environ.get("CIOS_QUEUE_ROOT", HOME / "cios/queue"))
CFG_PATH = Path(os.environ.get("CIOS_QUEUE_CONFIG", QROOT / "config.ini"))
DB_PATH = Path(os.environ.get("CIOS_QUEUE_DB", QROOT / "queue.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS ready_for_pr (
  id INTEGER PRIMARY KEY,
  source TEXT,
  job_id INTEGER,
  repo TEXT,
  worktree TEXT,
  branch TEXT,
  sha TEXT,
  title TEXT,
  body TEXT,
  base TEXT DEFAULT 'main',
  queued_at REAL,
  status TEXT,
  pr_number INTEGER,
  pr_url TEXT,
  opened_at REAL,
  opened_day TEXT,
  note TEXT
);
CREATE INDEX IF NOT EXISTS ready_for_pr_status ON ready_for_pr(status);
"""


def now_et(now=None):
    if now is None:
        return datetime.now(ET)
    if now.tzinfo is None:
        return now.replace(tzinfo=ET)
    return now.astimezone(ET)


def load_cfg(path=None):
    cfg = configparser.ConfigParser()
    cfg.read(str(path or CFG_PATH))
    return cfg


def _section(cfg=None):
    cfg = cfg or load_cfg()
    if cfg.has_section("github"):
        return cfg["github"]
    if cfg.has_section("worker"):
        return cfg["worker"]
    return {}


def hold_until(cfg=None):
    """First ET datetime when the hold is over, or None if unset/invalid."""
    raw = (_section(cfg).get("pr_hold_until") or "").strip()
    if not raw:
        return None
    raw = raw.replace("Z", "+00:00")
    try:
        if "T" in raw or " " in raw:
            dt = datetime.fromisoformat(raw.replace(" ", "T", 1))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=ET)
            return dt.astimezone(ET)
        parts = raw.split("-")
        if len(parts) != 3:
            return None
        y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
        return datetime(y, m, d, 0, 0, 0, tzinfo=ET)
    except (ValueError, TypeError):
        return None


def is_held(now=None, cfg=None):
    until = hold_until(cfg=cfg)
    if until is None:
        return False
    return now_et(now) < until


def hold_until_str(cfg=None):
    until = hold_until(cfg=cfg)
    if until is None:
        return ""
    return until.strftime("%Y-%m-%d")


def max_per_day(cfg=None):
    raw = (_section(cfg).get("pr_resume_max_per_day") or "5").strip()
    try:
        return max(1, int(raw))
    except ValueError:
        return 5


def db(path=None):
    p = Path(path or DB_PATH)
    p.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(p), timeout=30)
    c.execute("PRAGMA busy_timeout=30000")
    c.execute("PRAGMA synchronous=NORMAL")
    c.row_factory = sqlite3.Row
    ensure_schema(c)
    return c


def ensure_schema(c):
    c.executescript(SCHEMA)
    # Mergeable-state cache (2026-12-05 quota repair): conflicted PRs
    # burned 2 API calls per sweep forever. Cache the last mergeable
    # verdict so sweeps can skip DIRTY PRs without any API call and
    # re-check at most hourly.
    cols = {r[1] for r in c.execute("PRAGMA table_info(ready_for_pr)")}
    if "mergeable_state" not in cols:
        c.execute("ALTER TABLE ready_for_pr ADD COLUMN mergeable_state TEXT")
    if "mergeable_checked_at" not in cols:
        c.execute("ALTER TABLE ready_for_pr ADD COLUMN mergeable_checked_at REAL")
    # Quarantine accounting (2026-12-26, audit F6): a ready row that keeps
    # failing push/PR-create must stop being retried head-of-line forever.
    # attempts counts failed open attempts; at MAX_READY_ATTEMPTS the row
    # moves to status='quarantined' with quarantine_reason and its job to
    # needs-review, so the pacer wave can reach recoverable rows behind it.
    for col, ddl in (("attempts", "INTEGER DEFAULT 0"),
                     ("last_attempt_at", "REAL"),
                     ("quarantine_reason", "TEXT")):
        if col not in cols:
            c.execute("ALTER TABLE ready_for_pr ADD COLUMN %s %s" % (col, ddl))
    c.commit()


MAX_READY_ATTEMPTS = 3     # failed opens before quarantine
MAX_ROW_ATTEMPTS = MAX_READY_ATTEMPTS  # alias (#17280 naming)
# #17280: push timeout 60s and resume-lock wait strictly below it, so a
# hung push can never hold the lock hostage (was 300s push / 120s lock).
PUSH_TIMEOUT_SEC = 60
LOCK_TIMEOUT_SEC = 30
assert LOCK_TIMEOUT_SEC < PUSH_TIMEOUT_SEC
BATCH_ROW_LIMIT = 75       # rows attempted per resume_batch (lock hold bound)
BATCH_TIME_BUDGET = 540    # seconds per resume_batch (lock hold bound)


MERGEABLE_RECHECK_SEC = 3600


def _is_conflicted(pdata):
    """True when GitHub says the PR cannot merge due to conflicts."""
    if not isinstance(pdata, dict):
        return False
    return pdata.get("mergeable_state") == "dirty" or pdata.get("mergeable") is False


def ready_count(c=None):
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        row = c.execute(
            "SELECT COUNT(*) FROM ready_for_pr WHERE status='ready'"
        ).fetchone()
        return int(row[0])
    except sqlite3.Error:
        return 0
    finally:
        if own:
            c.close()


def status_line(now=None, cfg=None, c=None):
    n = ready_count(c)
    until = hold_until_str(cfg)
    if is_held(now=now, cfg=cfg):
        return "pr-hold until %s (%d ready)" % (until or "?", n)
    if until:
        return "pr-hold ended %s (resuming, %d ready, max %d/day)" % (
            until, n, max_per_day(cfg)
        )
    return "pr-hold off (%d ready)" % n


def verify_remote_branch(branch, sha="", repo=None, runner=None):
    """(ok, remote_sha, msg): branch on the GitHub remote at exactly sha
    (when given). Runs from REFERENCE, whose origin is GitHub -- never
    from a --local worktree whose origin is a local path (#17280)."""
    branch = (branch or "").strip(); sha = (sha or "").strip()
    if not branch or branch in ("main", "master"):
        return False, "", "invalid branch %r" % branch
    repo = Path(repo) if repo else (QROOT / "work" / "CIOS")
    if runner is not None:
        try:
            r = runner(["git", "-C", str(repo), "remote", "get-url", "origin"],
                       capture_output=True, text=True, timeout=30)
            url = (r.stdout or "").strip() if r.returncode == 0 else ""
            if "github.com" not in url:
                return False, "", "origin of %s is not GitHub (%s)" % (repo, url or "none")
            r = runner(["git", "-C", str(repo), "ls-remote", "origin",
                        "refs/heads/%s" % branch],
                       capture_output=True, text=True, timeout=PUSH_TIMEOUT_SEC)
            rc, out = r.returncode, r.stdout or ""
        except subprocess.TimeoutExpired:
            return False, "", "ls-remote timeout after %ds" % PUSH_TIMEOUT_SEC
        except Exception as e:
            return False, "", "ls-remote error %s" % type(e).__name__
    else:
        url = _origin_url(repo) if "_origin_url" in globals() else ""
        # _origin_url is defined below; at call time it exists.
        if "github.com" not in url:
            return False, "", "origin of %s is not GitHub (%s)" % (repo, url or "none")
        rc, out, _err = _git(repo, ["ls-remote", "origin",
                                    "refs/heads/%s" % branch],
                             timeout=PUSH_TIMEOUT_SEC)
    if rc != 0:
        return False, "", "ls-remote failed rc=%s" % rc
    remote_sha = ""
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == "refs/heads/%s" % branch:
            remote_sha = parts[0]; break
    if not remote_sha:
        return False, "", "branch %s not on remote" % branch
    if sha and remote_sha != sha:
        return False, remote_sha, "remote sha %s != expected %s" % (
            remote_sha[:12], sha[:12])
    return True, remote_sha, "verified on remote at %s" % remote_sha[:12]


def queue_ready(source, branch, sha="", title="", body="", repo="",
                worktree="", job_id=None, base="main", note="",
                c=None, now=None, verify=True, remote_fn=None):
    """Record a branch for PR: status='ready' ONLY if branch-on-remote
    + sha verified, else 'unpushed' (#17280). resume_batch picks up
    both (it pushes first), so unpushed is recoverable but no longer
    masquerades as PR-ready. Verification errors fail closed to
    'unpushed', never lose the row."""
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        now = now_et(now); ts = now.timestamp()
        source = (source or "unknown").strip()
        branch = (branch or "").strip(); sha = (sha or "").strip()
        if not branch:
            raise ValueError("queue_ready requires a branch")
        if verify:
            fn = remote_fn or verify_remote_branch
            try:
                ok, _rs, vmsg = fn(branch, sha)
            except Exception as e:
                ok, vmsg = False, "verify error %s" % type(e).__name__
        else:
            ok, vmsg = False, "verification skipped by caller"
        status = "ready" if ok else "unpushed"
        full_note = ((note + " | ") if note else "") + "queue_ready: " + vmsg
        existing = c.execute(
            "SELECT id FROM ready_for_pr WHERE source=? AND branch=? "
            "AND status IN ('ready','unpushed','quarantined')",
            (source, branch)).fetchone()
        if existing:
            c.execute(
                "UPDATE ready_for_pr SET sha=?, title=?, body=?, repo=?, "
                "worktree=?, job_id=?, base=?, note=?, queued_at=?, status=?, "
                "attempts=CASE WHEN ?='ready' THEN 0 ELSE attempts END, "
                "quarantine_reason=CASE WHEN ?='ready' THEN NULL "
                "ELSE quarantine_reason END WHERE id=?",
                (sha, title, body, repo, worktree, job_id, base or "main",
                 full_note, ts, status, status, status, existing["id"]))
            rid = existing["id"]
        else:
            cur = c.execute(
                "INSERT INTO ready_for_pr(source,job_id,repo,worktree,branch,sha,"
                "title,body,base,queued_at,status,note,attempts) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,0)",
                (source, job_id, repo, worktree, branch, sha, title, body,
                 base or "main", ts, status, full_note))
            rid = cur.lastrowid
        c.commit()
        return rid
    finally:
        if own:
            c.close()


def list_ready(c=None, status="ready"):
    own = c is None
    if own:
        c = db()
    try:
        rows = c.execute(
            "SELECT * FROM ready_for_pr WHERE status=? ORDER BY id",
            (status,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        if own:
            c.close()


def opened_today(c, now=None):
    day = now_et(now).strftime("%Y-%m-%d")
    row = c.execute(
        "SELECT COUNT(*) FROM ready_for_pr WHERE opened_day=?",
        (day,),
    ).fetchone()
    return int(row[0])


def record_opened(source, branch, pr_number, pr_url="", sha="", title="",
                  job_id=None, c=None, now=None):
    """Record a PR opened outside resume_batch (worker direct path).

    opened_today() counts every row stamped with today's opened_day, so
    direct opens must be recorded or the daily cap undercounts them
    (2026-12-02: PR #247 opened direct; the counter read 73 vs 74 PRs
    actually opened that ET day). Status 'pr-opened-direct' keeps
    merge_green() out of it: the direct path already waits on CI and
    merges inline.
    """
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        existing = c.execute(
            "SELECT id FROM ready_for_pr WHERE pr_number=?", (int(pr_number),)
        ).fetchone()
        if existing:
            return existing["id"]
        ts = now_et(now).timestamp()
        day = now_et(now).strftime("%Y-%m-%d")
        cur = c.execute(
            "INSERT INTO ready_for_pr(source,job_id,repo,worktree,branch,sha,"
            "title,body,base,queued_at,status,pr_number,pr_url,opened_at,"
            "opened_day,note) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ((source or "worker-direct").strip(), job_id, "", "", branch, sha,
             title, "", "main", ts, "pr-opened-direct", int(pr_number),
             pr_url, ts, day, "opened PR #%s (direct)" % pr_number),
        )
        c.commit()
        return cur.lastrowid
    finally:
        if own:
            c.close()


# ---------------- status reconciliation (job #17281, audit F6) ----------------
# The worker direct path recorded opens as 'pr-opened-direct' and never
# transitioned them, so 8,342 rows claimed to be open PRs that had long
# merged (DB overstated open PRs by ~8k vs GitHub's 411 on 2026-12-26).
# These functions are the single code path that moves an open-status row
# to its true status; the direct path calls mark_pr_status() inline and
# the weekly timer calls reconcile_with_github() as the backstop.
OPEN_PR_STATUSES = ("pr-opened-direct", "pr-opened")


def _pr_target_status(info):
    """True ready_for_pr status for a GitHub PR info dict, or None."""
    if not isinstance(info, dict):
        return None
    if info.get("merged") or info.get("merged_at"):
        return "merged"
    state = (info.get("state") or "").strip().lower()
    if state == "open":
        return "pr-opened"
    if state == "closed":
        return "closed"
    return None


def status_counts(c):
    return {r[0]: int(r[1]) for r in c.execute(
        "SELECT status, COUNT(*) FROM ready_for_pr GROUP BY status")}


def _reconcile_note(stamp, source, pr_number, target, old_status, prev_note):
    label = {"merged": "merged", "closed": "closed-unmerged",
             "pr-opened": "open"}[target]
    note = "reconciled %s (%s): GitHub PR #%s %s; was %s" % (
        stamp, source, pr_number, label, old_status)
    prev = (prev_note or "").strip()
    if prev and not prev.startswith("reconciled "):
        note += "; prev: " + prev[:160]
    return note


def reconcile_pr_statuses(pr_states, c=None, dry_run=False, now=None,
                          source="reconcile"):
    """Transition open-status rows to their GitHub-true status.

    pr_states maps PR number -> {"state": "open"|"closed",
    "merged_at": ...} (the REST list-pulls shape). Only rows in
    OPEN_PR_STATUSES are touched; terminal/other rows are never
    rewritten. Rows whose PR is absent from pr_states are left alone
    and reported as missing. Idempotent: a second run transitions 0.
    """
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        before = status_counts(c)
        stamp = now_et(now).strftime("%Y-%m-%d %H:%M %Z")
        rows = c.execute(
            "SELECT id, status, pr_number, note FROM ready_for_pr "
            "WHERE status IN (?, ?) AND pr_number IS NOT NULL ORDER BY id",
            OPEN_PR_STATUSES).fetchall()
        transitions = {}
        missing = []
        unchanged = 0
        for row in rows:
            num = int(row["pr_number"])
            info = pr_states.get(num)
            if info is None:
                info = pr_states.get(str(num))
            target = _pr_target_status(info)
            if target is None:
                missing.append(num)
                continue
            if target == row["status"]:
                unchanged += 1
                continue
            key = "%s->%s" % (row["status"], target)
            transitions[key] = transitions.get(key, 0) + 1
            if not dry_run:
                c.execute(
                    "UPDATE ready_for_pr SET status=?, note=? WHERE id=?",
                    (target,
                     _reconcile_note(stamp, source, num, target,
                                     row["status"], row["note"]),
                     row["id"]))
        if not dry_run:
            c.commit()
        return {
            "dry_run": bool(dry_run),
            "before": before,
            "after": status_counts(c) if not dry_run else dict(before),
            "transitions": transitions,
            "transitioned": sum(transitions.values()),
            "unchanged_open": unchanged,
            "missing": missing,
        }
    finally:
        if own:
            c.close()


def mark_pr_status(pr_number, github_state, merged=False, c=None,
                   commit=True, note=""):
    """Single-PR transition for the inline direct/review merge paths.

    Returns the row's true status, or None when no open-status row
    exists for the PR (already terminal, or never recorded). Commits
    immediately by default: holding the write transaction open across
    the caller's remaining git/CI work starves other lanes past their
    busy_timeout (same lesson as sync_reviews, 2026-12-01).
    """
    target = _pr_target_status({"state": github_state, "merged": merged})
    if target is None or not pr_number:
        return None
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        row = c.execute(
            "SELECT id, status, note FROM ready_for_pr WHERE pr_number=? "
            "AND status IN (?, ?) ORDER BY id LIMIT 1",
            (int(pr_number),) + OPEN_PR_STATUSES).fetchone()
        if row is None:
            return None
        if row["status"] != target:
            stamp = now_et().strftime("%Y-%m-%d %H:%M %Z")
            c.execute(
                "UPDATE ready_for_pr SET status=?, note=? WHERE id=?",
                (target,
                 _reconcile_note(stamp, "inline", int(pr_number), target,
                                 row["status"], note or row["note"]),
                 row["id"]))
            if commit:
                c.commit()
        return target
    finally:
        if own:
            c.close()


def fetch_all_pr_states(cfg=None, gh_fn=None, per_page=100, max_pages=500):
    """All PR states via paginated list-pulls (~140 calls for 13.6k PRs,
    vs one GET per row). Returns (states, stats). Raises RuntimeError
    on 403/429 or any non-200 so the caller stops instead of
    reconciling against a partial picture."""
    cfg = cfg or load_cfg()
    gh_fn = gh_fn or (lambda method, path, body=None:
                      _default_gh(cfg, method, path, body))
    stats = {"api_calls": 0, "pages": 0,
             "rate_remaining_before": None, "rate_remaining_after": None}

    def _rate(key):
        code, data = gh_fn("GET", "https://api.github.com/rate_limit")
        stats["api_calls"] += 1
        if code == 200 and isinstance(data, dict):
            stats[key] = (data.get("rate") or {}).get("remaining")

    _rate("rate_remaining_before")
    states = {}
    page = 1
    while page <= max_pages:
        code, data = gh_fn(
            "GET",
            "/pulls?state=all&per_page=%d&page=%d"
            "&sort=created&direction=desc" % (per_page, page))
        stats["api_calls"] += 1
        stats["pages"] += 1
        if code in (403, 429):
            raise RuntimeError(
                "GitHub rate limited HTTP %s on pulls page %d; "
                "stopping reconcile (no rows changed)" % (code, page))
        if code != 200 or not isinstance(data, list):
            raise RuntimeError(
                "list pulls page %d failed HTTP %s; stopping "
                "reconcile (no rows changed)" % (page, code))
        for pr in data:
            if isinstance(pr, dict) and pr.get("number") is not None:
                states[int(pr["number"])] = {
                    "state": pr.get("state"),
                    "merged_at": pr.get("merged_at"),
                    "html_url": pr.get("html_url") or "",
                }
        if len(data) < per_page:
            break
        page += 1
    else:
        raise RuntimeError(
            "list pulls exceeded %d pages; stopping reconcile" % max_pages)
    _rate("rate_remaining_after")
    stats["prs_seen"] = len(states)
    return states, stats

def reconcile_with_github(cfg=None, c=None, gh_fn=None, dry_run=False,
                          threshold=50, state_file=None, alert_file=None,
                          now=None):
    """Fetch GitHub PR states, reconcile open rows, report the delta.

    Delta = GitHub-open minus DB-open (pr-opened + pr-opened-direct).
    Residual categories are itemized (GitHub-open with no DB row,
    DB-open not open on GitHub, open PRs tracked under other DB
    statuses, rows missing from GitHub) so a nonzero delta is
    explained, not just counted. Writes the state file every run and
    a single consolidated alert file when |delta| > threshold.
    """
    cfg = cfg or load_cfg()
    gh_fn = gh_fn or (lambda method, path, body=None:
                      _default_gh(cfg, method, path, body))
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        before = status_counts(c)
        states, stats = fetch_all_pr_states(cfg=cfg, gh_fn=gh_fn)
        # Pagination races (PRs created mid-scan) can drop a row's PR
        # from the list; fall back to a single GET for each missing
        # open-row PR, capped so a broken list cannot burn quota.
        open_rows = c.execute(
            "SELECT DISTINCT pr_number FROM ready_for_pr "
            "WHERE status IN (?, ?) AND pr_number IS NOT NULL",
            OPEN_PR_STATUSES).fetchall()
        missing = [int(r[0]) for r in open_rows if int(r[0]) not in states]
        fallback = {"attempted": 0, "found": 0, "not_found": []}
        for num in missing[:200]:
            code, data = gh_fn("GET", "/pulls/%d" % num)
            stats["api_calls"] += 1
            fallback["attempted"] += 1
            if code in (403, 429):
                raise RuntimeError(
                    "GitHub rate limited HTTP %s on PR #%d fallback; "
                    "stopping reconcile (no rows changed)" % (code, num))
            if code == 200 and isinstance(data, dict):
                states[num] = {"state": data.get("state"),
                               "merged_at": data.get("merged_at"),
                               "html_url": data.get("html_url") or ""}
                fallback["found"] += 1
            elif code == 404:
                fallback["not_found"].append(num)
        result = reconcile_pr_statuses(
            states, c=c, dry_run=dry_run, now=now, source="reconcile")
        gh_open = {n for n, i in states.items()
                   if (i.get("state") or "") == "open"}
        if dry_run:
            # Project DB-open after the would-be transitions.
            db_open = {n for n in
                       (int(r[0]) for r in open_rows)
                       if _pr_target_status(states.get(n)) == "pr-opened"}
        else:
            db_open = {int(r[0]) for r in c.execute(
                "SELECT DISTINCT pr_number FROM ready_for_pr "
                "WHERE status IN (?, ?) AND pr_number IS NOT NULL",
                OPEN_PR_STATUSES)}
        other_status_open = {}
        for r in c.execute(
                "SELECT status, pr_number FROM ready_for_pr "
                "WHERE pr_number IS NOT NULL AND status NOT IN (?, ?)",
                OPEN_PR_STATUSES):
            if int(r[1]) in gh_open:
                other_status_open[r[0]] = other_status_open.get(r[0], 0) + 1
        delta = len(gh_open) - len(db_open)
        report = {
            "ts": now_et(now).isoformat(),
            "dry_run": bool(dry_run),
            "before": before,
            "after": result["after"],
            "transitions": result["transitions"],
            "transitioned": result["transitioned"],
            "unchanged_open": result["unchanged_open"],
            "missing_from_github": result["missing"],
            "fallback": fallback,
            "github_open": len(gh_open),
            "db_open": len(db_open),
            "delta_github_minus_db": delta,
            "threshold": int(threshold),
            "alert": abs(delta) > int(threshold),
            "residual": {
                "github_open_no_db_open_row": sorted(gh_open - db_open),
                "db_open_not_github_open": sorted(db_open - gh_open),
                "github_open_tracked_other_status": other_status_open,
            },
            "api": stats,
        }
        if state_file:
            Path(state_file).parent.mkdir(parents=True, exist_ok=True)
            Path(state_file).write_text(json.dumps(report, indent=1))
        if alert_file:
            ap = Path(alert_file)
            if report["alert"]:
                first_seen = report["ts"]
                try:
                    prev = json.loads(ap.read_text())
                    if prev.get("delta_github_minus_db") is not None:
                        first_seen = prev.get("first_seen") or first_seen
                except Exception:
                    pass
                ap.parent.mkdir(parents=True, exist_ok=True)
                ap.write_text(json.dumps({
                    "alert": "pr-reconcile-delta",
                    "first_seen": first_seen,
                    "last_seen": report["ts"],
                    "delta_github_minus_db": delta,
                    "github_open": len(gh_open),
                    "db_open": len(db_open),
                    "threshold": int(threshold),
                    "residual_counts": {
                        k: (len(v) if isinstance(v, list) else v)
                        for k, v in report["residual"].items()},
                    "state_file": str(state_file or ""),
                }, indent=1))
            elif ap.exists():
                ap.unlink()
        return report
    finally:
        if own:
            c.close()


def _resume_lock(timeout=LOCK_TIMEOUT_SEC):
    """Exclusive cross-process lock serializing resume_batch cap accounting.

    Every worker cycle calls resume_batch(); without serialization,
    concurrent batches each read the same `already` count and each open
    up to the cap (2026-12-02 00:00 ET: three batches opened 73 PRs
    against a cap of 25). Blocking flock: later batches wait, then
    re-read the true count and stop at the cap.
    """
    p = QROOT / "pr-resume.lock"
    p.parent.mkdir(parents=True, exist_ok=True)
    lf = open(p, "a+")
    import time as _t
    _dl = _t.time() + max(1, int(timeout))
    while True:
        try:
            fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB); break
        except OSError:
            if _t.time() >= _dl:
                raise TimeoutError("pr-resume lock held >%ds" % int(timeout))
            _t.sleep(1)
    return lf


def _mark_job(c, job_id, state, **kw):
    if not job_id:
        return
    try:
        qdir = str(QROOT)
        if qdir not in sys.path:
            sys.path.insert(0, qdir)
        import cq
        cq.set_state(c, job_id, state, **kw)
    except Exception:
        sets = ["state=?", "updated_at=?"]
        vals = [state, time.time()]
        for k, v in kw.items():
            sets.append("%s=?" % k)
            vals.append(v)
        vals.append(job_id)
        try:
            c.execute("UPDATE jobs SET %s WHERE id=?" % ", ".join(sets), vals)
        except sqlite3.Error:
            pass


def _git(cand, args, timeout=60):
    """subprocess git that never raises TimeoutExpired/OSError to callers.

    An uncaught push timeout crashed the whole pacer wave (68 times in
    pr-pacer-scheduler.log) and left the row note unchanged, so the same
    head row was retried forever. Returns (rc, stdout, stderr)."""
    try:
        r = subprocess.run(["git", "-C", str(cand)] + args,
                           capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout or "", r.stderr or ""
    except subprocess.TimeoutExpired:
        return -1, "", "timeout after %ds" % timeout
    except OSError as e:
        return -1, "", "%s: %s" % (type(e).__name__, e)


def _origin_url(cand):
    rc, out, _ = _git(cand, ["remote", "get-url", "origin"], timeout=30)
    return out.strip() if rc == 0 else ""


def _branch_on_origin(repo, branch):
    """Verify-push: branch actually present on the GitHub remote."""
    rc, out, _ = _git(repo, ["ls-remote", "--heads", "origin",
                             "refs/heads/%s" % branch], timeout=PUSH_TIMEOUT_SEC)
    return rc == 0 and bool(out.strip())


def _default_push(item):
    work = item.get("worktree") or ""
    branch = item.get("branch") or ""
    if not branch:
        return False, "missing worktree or branch"
    if branch in ("main", "master"):
        return False, "refusing to push default branch %s" % branch
    # Push ONLY from a clone whose origin is GitHub, preferring the
    # candidate whose branch sha matches the row, then REFERENCE.
    # 2026-12-26 root cause: 291/311 ready rows recorded worktree
    # work/colab-ingest, whose origin is the LOCAL REFERENCE repo.
    # Pushing from there "succeeded" locally, the branch never reached
    # GitHub (290/311 absent on origin), and every PR create failed
    # 422 head-invalid, retried head-of-line forever.
    reference = QROOT / "work" / "CIOS"
    candidates = []
    for cand in ([Path(work)] if work else []) + [reference]:
        if cand not in candidates:
            candidates.append(cand)
    scored = []
    for cand in candidates:
        if not (cand / ".git").exists():
            continue
        rc, out, _ = _git(cand, ["rev-parse", "--verify", branch], timeout=60)
        if rc != 0:
            continue
        sha = out.strip()
        row_sha = (item.get("sha") or "").strip()
        scored.append((
            1 if row_sha and sha == row_sha else 0,
            1 if "github.com" in _origin_url(cand) else 0,
            1 if cand == reference else 0,
            cand))
    scored.sort(key=lambda t: t[:3], reverse=True)
    repo = scored[0][3] if scored and scored[0][1] else None
    if repo is None:
        # Branch may exist only on the GitHub remote (created on EC2/old
        # host; Contabo REFERENCE never fetched it). Fetch it into
        # REFERENCE so the push below becomes a no-op and PR creation
        # proceeds against the remote head. (2026-12-09: 230 ready rows
        # stalled on "local branch missing" while branches sat on origin.)
        # Branch object may live only in a --local worktree (colab-ingest):
        # fetch it into REFERENCE first, then the push below goes to GitHub.
        fetched_local = False
        for cand in candidates:
            if cand == reference or not (cand / ".git").exists():
                continue
            rc0, _, _ = _git(cand, ["rev-parse", "--verify",
                                    "refs/heads/%s" % branch], timeout=30)
            if rc0 != 0:
                continue
            rc0, _, _ = _git(reference, ["fetch", str(cand),
                                         "+refs/heads/%s:refs/heads/%s"
                                         % (branch, branch)],
                             timeout=PUSH_TIMEOUT_SEC)
            if rc0 == 0:
                fetched_local = True
                break
        if fetched_local:
            repo = reference
            rc, err = 0, ""
        else:
            rc, _, err = _git(reference, ["fetch", "origin",
                                          "+refs/heads/%s:refs/heads/%s"
                                          % (branch, branch)],
                              timeout=PUSH_TIMEOUT_SEC)
        if fetched_local:
            pass
        elif rc == 0:
            repo = reference
        elif _branch_on_origin(reference, branch):
            return True, "already on origin (fetch failed: %s)" % err[-120:]
        else:
            return False, "local branch missing"
    rc, out, err = _git(repo, ["push", "-u", "origin",
                               "%s:refs/heads/%s" % (branch, branch)],
                        timeout=PUSH_TIMEOUT_SEC)
    if rc != 0:
        # Non-fast-forward means the branch is already on origin with a
        # diverged/newer head: open the PR from the remote head instead
        # of retrying a push that can never succeed (never force-push).
        if _branch_on_origin(repo, branch):
            return True, "already on origin; push rejected, using remote head"
        msg = (err or out or "")[-200:].replace("\n", " ")
        msg = msg.replace(os.environ.get("GITHUB_TOKEN", "\x00"), "")
        if "timeout after" in msg:
            return False, "push timeout: %s" % msg
        return False, "push failed: %s" % msg
    ok, _rs, vmsg = verify_remote_branch(branch, (item.get("sha") or "").strip(),
                                         repo=repo)
    if not ok:
        return False, "push unverified: %s" % vmsg
    return True, "pushed and %s" % vmsg


def _record_open_failure(c, item, msg, terminal=False):
    """Count a failed open attempt; quarantine at MAX_READY_ATTEMPTS.

    Quarantined rows leave status='ready' (no more head-of-line retry)
    and their job moves ready-for-pr -> needs-review with the reason,
    instead of zombieing in ready-for-pr. Returns True if quarantined."""
    attempts = int(item.get("attempts") or 0) + 1
    now_ts = time.time()
    if terminal or attempts >= MAX_READY_ATTEMPTS:
        reason = "quarantined after %d failed open attempts: %s" % (
            attempts, msg[:300])
        c.execute(
            "UPDATE ready_for_pr SET status='quarantined', attempts=?, "
            "last_attempt_at=?, quarantine_reason=?, note=? WHERE id=?",
            (attempts, now_ts, reason, reason, item["id"]))
        job_id = item.get("job_id")
        if job_id:
            row = c.execute("SELECT state FROM jobs WHERE id=?",
                            (job_id,)).fetchone()
            if row and row[0] == "ready-for-pr":
                _mark_job(c, job_id, "needs-review", result=reason[:500])
        c.commit()
        return True
    c.execute(
        "UPDATE ready_for_pr SET attempts=?, last_attempt_at=?, note=? "
        "WHERE id=?", (attempts, now_ts, msg[:500], item["id"]))
    c.commit()
    return False


def _record_failure(c, item, msg):
    """Alias used by paced_open (#17280); same cap/quarantine path."""
    return _record_open_failure(c, item, msg)


def _branch_sets(reference=None):
    """(origin_branches, local_branches) for REFERENCE, one call each."""
    reference = reference or (QROOT / "work" / "CIOS")
    _, out, _ = _git(reference, ["for-each-ref",
                                 "--format=%(refname:short)", "refs/heads"],
                     timeout=120)
    local = set(out.splitlines())
    _, out, _ = _git(reference, ["ls-remote", "--heads", "origin"],
                     timeout=180)
    origin = set()
    for line in out.splitlines():
        if "refs/heads/" in line:
            origin.add(line.split("refs/heads/", 1)[1].strip())
    return origin, local


def reconcile_zombies(c=None, dry_run=False, origin_branches=None,
                      local_branches=None):
    """Transition zombie ready rows (audit F6, 419 on 2026-12-26).

    A 'skipped' ready row whose job still sits in ready-for-pr: if the
    branch exists on origin or locally the row is recoverable -> back to
    'ready' with attempts reset; if the branch exists nowhere the row is
    quarantined and the job moves to needs-review. ready-for-pr jobs
    with no ready row at all also move to needs-review. Idempotent."""
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        if origin_branches is None or local_branches is None:
            origin_branches, local_branches = _branch_sets()
        out = {"requeued": 0, "quarantined": 0, "jobs_needs_review": 0,
               "dry_run": bool(dry_run)}
        handled_jobs = set()
        rows = c.execute(
            "SELECT r.* FROM ready_for_pr r JOIN jobs j ON j.id=r.job_id "
            "WHERE r.status='skipped' AND j.state='ready-for-pr' "
            "AND NOT EXISTS (SELECT 1 FROM ready_for_pr r2 "
            "WHERE r2.job_id=r.job_id AND r2.status IN "
            "('ready','pr-opened','pr-opened-direct')) ORDER BY r.id"
        ).fetchall()
        for row in rows:
            item = dict(row)
            handled_jobs.add(item.get("job_id"))
            branch = item.get("branch") or ""
            if branch in origin_branches or branch in local_branches:
                out["requeued"] += 1
                if not dry_run:
                    c.execute(
                        "UPDATE ready_for_pr SET status='ready', attempts=0,"
                        " quarantine_reason=NULL, note=? WHERE id=?",
                        ("recovery: branch exists (%s); requeued by zombie "
                         "reconcile" % ("origin" if branch in origin_branches
                                        else "local"), item["id"]))
            else:
                out["quarantined"] += 1
                out["jobs_needs_review"] += 1
                reason = ("quarantined: branch %s missing on origin and "
                          "locally; ready row was skipped, job zombie in "
                          "ready-for-pr" % branch)
                if not dry_run:
                    c.execute(
                        "UPDATE ready_for_pr SET status='quarantined', "
                        "quarantine_reason=?, note=? WHERE id=?",
                        (reason, reason, item["id"]))
                    _mark_job(c, item.get("job_id"), "needs-review",
                              result=reason[:500])
        orphans = c.execute(
            "SELECT j.id FROM jobs j WHERE j.state='ready-for-pr' AND "
            "NOT EXISTS (SELECT 1 FROM ready_for_pr r WHERE r.job_id=j.id "
            "AND r.status IN ('ready','pr-opened','pr-opened-direct',"
            "'quarantined'))").fetchall()
        for (job_id,) in orphans:
            if job_id in handled_jobs:
                continue
            # A job whose only row was just quarantined above already
            # moved to needs-review; re-check state before counting.
            row = c.execute("SELECT state FROM jobs WHERE id=?",
                            (job_id,)).fetchone()
            if not row or row[0] != "ready-for-pr":
                continue
            out["jobs_needs_review"] += 1
            if not dry_run:
                _mark_job(c, job_id, "needs-review",
                          result="quarantined: ready-for-pr job with no "
                                 "ready row / no branch recorded")
        if not dry_run:
            c.commit()
        out["counts"] = status_counts(c)
        return out
    finally:
        if own:
            c.close()


def pr_status(c=None):
    """Ready/quarantine counts + oldest ready age (watchdog metric)."""
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        counts = status_counts(c)
        row = c.execute(
            "SELECT COUNT(*), MIN(queued_at) FROM ready_for_pr "
            "WHERE status='ready'").fetchone()
        jobs_ready = c.execute(
            "SELECT COUNT(*) FROM jobs WHERE state='ready-for-pr'"
        ).fetchone()[0]
        return {
            "ready_rows": counts.get("ready", 0),
            "quarantined_rows": counts.get("quarantined", 0),
            "pr_opened_rows": counts.get("pr-opened", 0),
            "pr_opened_direct_rows": counts.get("pr-opened-direct", 0),
            "skipped_rows": counts.get("skipped", 0),
            "jobs_ready_for_pr": jobs_ready,
            "oldest_ready_age_d": (round((time.time() - row[1]) / 86400.0, 1)
                                   if row and row[1] else None),
            "counts": counts,
        }
    finally:
        if own:
            c.close()


def _token(cfg=None):
    path = (_section(cfg).get("token_file") or "").strip()
    if not path:
        return ""
    p = Path(os.path.expanduser(path))
    if not p.is_file():
        return ""
    return p.read_text().strip()


def _default_gh(cfg, method, path, body=None, token=None):
    owner = _section(cfg).get("owner") or ""
    repo = _section(cfg).get("repo") or ""
    tok = token if token is not None else _token(cfg)
    url = path
    if path.startswith("/"):
        url = "https://api.github.com/repos/%s/%s%s" % (owner, repo, path)
    req = urllib.request.Request(
        url, method=method,
        data=json.dumps(body).encode() if body is not None else None,
    )
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "cios-pr-hold")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            payload = json.loads(r.read() or b"{}")
            if method == "GET":
                try:
                    import gh_fallback
                    gh_fallback.log_serving("rest", method, path, r.status)
                except Exception:
                    pass
            return r.status, payload
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read() or b"{}")
        except Exception:
            payload = {}
        if method == "GET":
            try:
                import gh_fallback
                hdrs = dict(e.headers or {})
                if gh_fallback.is_secondary_limit(e.code, payload, hdrs):
                    ra = gh_fallback.retry_after_seconds(hdrs, payload)
                    gh_fallback.log_serving("rest", method, path, e.code,
                                            "secondary-limit retry-after=%ss backoff" % ra)
                    gh_fallback.note_limit("rest", ra)
                else:
                    gh_fallback.log_serving("rest", method, path, e.code)
            except Exception:
                pass
        return e.code, payload


def _ci_status(gh_fn, sha):
    """Verdict from the latest check run per name on the head sha.

    Workflow-run aggregation misreads shas with several runs (push +
    pull_request, billing-era failures, rerun attempts); GitHub branch
    protection itself keys on the latest check run per name, so mirror it.
    """
    code, data = gh_fn("GET", "/commits/%s/check-runs?per_page=100" % sha)
    if code != 200:
        return "unreadable", "check-runs HTTP %s" % code
    latest = {}
    for cr in data.get("check_runs") or []:
        name = cr.get("name") or "?"
        prev = latest.get(name)
        if prev is None or (cr.get("started_at") or "") >= (prev.get("started_at") or ""):
            latest[name] = cr
    if not latest:
        return "pending", "no check runs yet"
    summ = ", ".join(
        "%s=%s" % (n, cr.get("conclusion") or cr.get("status"))
        for n, cr in sorted(latest.items())
    )
    if any((cr.get("status") or "") != "completed" for cr in latest.values()):
        return "pending", summ
    ok = {"success", "skipped", "neutral"}
    hold = {"cancelled", "timed_out", "stale", "action_required", None}
    conclusions = [cr.get("conclusion") for cr in latest.values()]
    if any(c in hold for c in conclusions) and not any(c == "failure" for c in conclusions):
        return "pending", summ
    if all(c in ok for c in conclusions) and any(c == "success" for c in conclusions):
        return "green", summ
    return "red", summ


def resume_batch(now=None, cfg=None, c=None, push_fn=None, gh_fn=None, limit=None,
                 max_rows=None, time_budget=None, lock_timeout=LOCK_TIMEOUT_SEC):
    """Open PRs for queued ready work, at most max_per_day per Eastern day.

    No-op while the hold is active. Returns a short status string.
    """
    cfg = cfg or load_cfg()
    if is_held(now=now, cfg=cfg):
        return "held: " + status_line(now=now, cfg=cfg, c=c)
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    lock_f = _resume_lock(timeout=lock_timeout)
    try:
        cap = limit if limit is not None else max_per_day(cfg)
        already = opened_today(c, now=now)
        room = max(0, cap - already)
        if room <= 0:
            return "resume cap reached (%d already opened today, max %d)" % (already, cap)
        push_fn = push_fn or _default_push
        gh_fn = gh_fn or (lambda method, path, body=None: _default_gh(cfg, method, path, body))
        opened = []
        rows = c.execute(
            "SELECT r.* FROM ready_for_pr r LEFT JOIN jobs j ON j.id = r.job_id "
            "WHERE r.status IN ('ready','unpushed') "
            "AND COALESCE(r.attempts,0) < %d "
            "ORDER BY COALESCE(j.morder, 0) ASC, r.id ASC" % MAX_READY_ATTEMPTS
        ).fetchall()
        day = now_et(now).strftime("%Y-%m-%d")
        ts = now_et(now).timestamp()
        # Bound the batch: iterating ALL ready rows (311, each push up to
        # 300s) held pr-resume.lock for hours; the pacer waited 120s and
        # died every wave since 2026-12-23. Cap rows attempted + wall
        # time so the lock always turns over.
        row_cap = int(max_rows) if max_rows else BATCH_ROW_LIMIT
        deadline = time.time() + (int(time_budget) if time_budget
                                  else BATCH_TIME_BUDGET)
        attempted = 0
        quarantined = 0
        throttled = None
        for row in rows:
            if attempted >= row_cap or time.time() >= deadline:
                break
            if len(opened) >= room:
                break
            # Re-read the day count before each open: a concurrent batch
            # or a direct-path open may have consumed the remaining room
            # since `already` was computed. Per-row commits above make
            # this count include this batch's own opens.
            if opened_today(c, now=now) >= cap:
                break
            item = dict(row)
            if (item.get("branch") or "") in ("main", "master"):
                if _record_open_failure(
                        c, item, "refusing to open a PR from the default "
                        "branch", terminal=True):
                    quarantined += 1
                continue
            note0 = item.get("note") or ""
            if note0.startswith("local branch missing"):
                # Branch may have been recovered since; one fresh attempt
                # via push_fn (fetch-from-origin fallback) decides. Only
                # a repeated missing-branch failure quarantines (attempts).
                pass
            attempted += 1
            try:
                ok, msg = push_fn(item)
            except Exception as e:  # push_fn must never crash the wave
                ok, msg = False, "push error %s: %s" % (type(e).__name__, e)
            if not ok:
                if _record_open_failure(c, item, msg):
                    quarantined += 1
                continue
            body = {
                "title": item.get("title") or item["branch"],
                "head": item["branch"],
                "base": item.get("base") or "main",
                "body": (item.get("body") or "") + "\n\nQueued during the GitHub Actions minutes hold; opened automatically after 2026-12-01.",
            }
            code, pr = gh_fn("POST", "/pulls", body)
            if code in (403, 429):
                # Secondary limit: stop the wave, do not hammer the next
                # rows and do not count this against the row.
                throttled = code
                c.execute("UPDATE ready_for_pr SET note=? WHERE id=?",
                          ("PR create HTTP %s throttled; wave stopped for "
                           "backoff" % code, item["id"]))
                c.commit()
                break
            if code not in (200, 201) or not (pr or {}).get("number"):
                detail = str(pr)[:300]
                if "already exists" in detail:
                    # PR already open for this head: adopt it.
                    owner = _section(cfg).get("owner") or ""
                    gcode, found = gh_fn(
                        "GET", "/pulls?state=all&head=%s:%s"
                        % (owner, item["branch"]))
                    if gcode == 200 and isinstance(found, list) and found:
                        pr = found[0]
                        code = 200
                    else:
                        if _record_open_failure(
                                c, item, "PR create HTTP %s: %s"
                                % (code, detail)):
                            quarantined += 1
                        continue
                elif "No commits between" in detail:
                    if _record_open_failure(
                            c, item, "PR create HTTP %s: no commits between "
                            "base and head" % code, terminal=True):
                        quarantined += 1
                    continue
                else:
                    if _record_open_failure(
                            c, item, "PR create HTTP %s: %s" % (code, detail)):
                        quarantined += 1
                    continue
            num, url = pr["number"], pr.get("html_url") or ""
            sha = ((pr.get("head") or {}).get("sha")) or item.get("sha") or ""
            c.execute(
                "UPDATE ready_for_pr SET status='pr-opened', pr_number=?, pr_url=?, "
                "sha=?, opened_at=?, opened_day=?, note=? WHERE id=?",
                (num, url, sha, ts, day, "opened PR #%s" % num, item["id"]),
            )
            _mark_job(c, item.get("job_id"), "review", pr_url=url, pr_number=num,
                      branch=item["branch"], result="PR #%s opened after pr-hold" % num)
            opened.append("#%s" % num)
            c.commit()  # per-row commit: never hold the write lock across push/gh calls
        c.commit()
        suffix = " [attempted %d, quarantined %d%s]" % (
            attempted, quarantined,
            ", throttled HTTP %s" % throttled if throttled else "")
        if not opened:
            return "resume: no PR opened (%d already today, %d ready)%s" % (
                already, ready_count(c), suffix)
        return "opened %s (%d today, max %d)%s" % (
            ", ".join(opened), already + len(opened), cap, suffix)
    finally:
        try:
            fcntl.flock(lock_f, fcntl.LOCK_UN)
            lock_f.close()
        except Exception:
            pass
        if own:
            c.close()


def merge_green(now=None, cfg=None, c=None, gh_fn=None, time_budget=480):
    """Squash-merge queued PRs whose Actions runs are green. No-op while held."""
    cfg = cfg or load_cfg()
    if is_held(now=now, cfg=cfg):
        return "held: " + status_line(now=now, cfg=cfg, c=c)
    own = c is None
    if own:
        c = db()
    else:
        ensure_schema(c)
    try:
        gh_fn = gh_fn or (lambda method, path, body=None: _default_gh(cfg, method, path, body))
        # Quota discipline (2026-12-04): re-checking every open PR every
        # cycle burned the whole GitHub quota and stalled merges. Check
        # remaining quota first (rate_limit endpoint is free); skip the
        # sweep when low, and stop the sweep on the first 403.
        # A failed quota READ is not zero quota (2026-12-05 pacer fix):
        # distinguish read failure (local/tooling cause, pause
        # conservatively) from a true low reading (GitHub cause).
        try:
            _rc, _rl = gh_fn("GET", "https://api.github.com/rate_limit")
            if _rc != 200 or not isinstance(_rl, dict) or "rate" not in _rl:
                return ("merge: quota read failed (rc=%s); pausing sweep "
                        "[cause=local/read-failure]" % _rc)
            _rem = int((_rl.get("rate") or {}).get("remaining") or 0)
        except Exception as _e:
            return ("merge: quota read failed (%s); pausing sweep "
                    "[cause=local/read-failure]" % type(_e).__name__)
        if _rem < 800:
            return ("merge: quota low (%d remaining); skipping re-check "
                    "sweep [cause=github/quota]" % _rem)
        merged = []
        skipped_conflicted = 0
        now_ts = now_et(now).timestamp()
        rows = c.execute(
            "SELECT * FROM ready_for_pr WHERE status='pr-opened' AND pr_number IS NOT NULL "
            "ORDER BY COALESCE(mergeable_checked_at,0) ASC, id DESC LIMIT 120"
        ).fetchall()
        _merge_deadline = time.time() + int(time_budget)
        for row in rows:
            if time.time() >= _merge_deadline:
                break  # bounded sweep: wave must finish + log within scheduler timeout
            item = dict(row)
            # Quota conservation: a PR GitHub already called DIRTY
            # (conflicted) cannot merge until rebased/superseded.
            # Skip it with zero API calls; re-check at most hourly.
            if (item.get("mergeable_state") == "dirty"
                    and now_ts - float(item.get("mergeable_checked_at") or 0)
                    < MERGEABLE_RECHECK_SEC):
                skipped_conflicted += 1
                continue
            sha = item.get("sha") or ""
            # Refresh from the live PR head: rebases move the head, and a
            # stale row sha would check CI on a commit nobody will merge.
            pcode, pdata = gh_fn("GET", "/pulls/%s" % item["pr_number"])
            if pcode in (403, 429):
                return "merge: %s rate-limited; stopping sweep (%s merged)" % (
                    pcode,
                    ", ".join(merged) if merged else "none")
            if pcode == 200 and isinstance(pdata, dict) \
                    and (pdata.get("state") or "") == "closed":
                # Terminal on GitHub: record it, never re-check (F6).
                mark_pr_status(item["pr_number"], "closed",
                               merged=bool(pdata.get("merged_at")
                                           or pdata.get("merged")),
                               c=c, note="merge_green sweep")
                continue
            if pcode == 200 and isinstance(pdata, dict):
                head_sha = ((pdata.get("head") or {}).get("sha") or "")
                if head_sha and head_sha != sha:
                    sha = head_sha
                    c.execute("UPDATE ready_for_pr SET sha=? WHERE id=?", (sha, item["id"]))
                c.execute(
                    "UPDATE ready_for_pr SET mergeable_state=?, "
                    "mergeable_checked_at=? WHERE id=?",
                    (pdata.get("mergeable_state") or "", now_ts, item["id"]),
                )
                c.commit()
                if _is_conflicted(pdata):
                    c.execute(
                        "UPDATE ready_for_pr SET note=? WHERE id=?",
                        ("PR conflicted (mergeable_state=dirty); "
                         "re-check after 1h", item["id"]),
                    )
                    c.commit()
                    skipped_conflicted += 1
                    continue
            if not sha:
                continue
            st, summ = _ci_status(gh_fn, sha)
            if st != "green":
                c.execute(
                    "UPDATE ready_for_pr SET note=? WHERE id=?",
                    ("CI %s: %s" % (st, summ), item["id"]),
                )
                c.commit()
                continue
            code, m = gh_fn(
                "PUT",
                "/pulls/%s/merge" % item["pr_number"],
                {"merge_method": "squash", "sha": sha,
                 "commit_title": "%s (#%s)" % (item.get("title") or item["branch"], item["pr_number"])},
            )
            if code == 200 and (m or {}).get("merged"):
                c.execute(
                    "UPDATE ready_for_pr SET status='merged', note=? WHERE id=?",
                    ("squash-merged; CI %s" % summ, item["id"]),
                )
                _mark_job(
                    c, item.get("job_id"), "done",
                    result="squash-merged PR #%s after pr-hold" % item["pr_number"],
                )
                merged.append("#%s" % item["pr_number"])
                c.commit()  # per-row commit: never hold the write lock across gh calls
            else:
                if code == 405:
                    # Not mergeable (conflicts appeared since the GET):
                    # cache DIRTY so later sweeps skip without calls.
                    c.execute(
                        "UPDATE ready_for_pr SET mergeable_state='dirty', "
                        "mergeable_checked_at=?, note=? WHERE id=?",
                        (now_ts,
                         "merge HTTP 405 (not mergeable); re-check after 1h",
                         item["id"]),
                    )
                    skipped_conflicted += 1
                else:
                    c.execute(
                        "UPDATE ready_for_pr SET note=? WHERE id=?",
                        ("merge HTTP %s: %s" % (code, str(m)[:160]), item["id"]),
                    )
                c.commit()
        c.commit()
        suffix = (" (%d conflicted skipped)" % skipped_conflicted
                  if skipped_conflicted else "")
        if not merged:
            return "merge: none green" + suffix
        return "merged " + ", ".join(merged) + suffix
    finally:
        if own:
            c.close()


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="CIOS GitHub PR hold / ready-for-PR queue")
    p.add_argument("--held", action="store_true", help="exit 0 if the hold is active")
    p.add_argument("--status", action="store_true", help="print a one-line hold status")
    p.add_argument("--queue", action="store_true", help="record a ready-for-PR item")
    p.add_argument("--resume", action="store_true", help="open a day's PR batch")
    p.add_argument("--merge", action="store_true", help="merge green queued PRs")
    p.add_argument("--zombies", action="store_true",
                   help="reconcile zombie skipped ready rows / orphan ready jobs")
    p.add_argument("--pr-status", action="store_true",
                   help="print ready/quarantine counts as JSON")
    p.add_argument("--reconcile", action="store_true",
                   help="reconcile open ready_for_pr statuses vs GitHub")
    p.add_argument("--dry-run", action="store_true",
                   help="with --reconcile: report only, change no rows")
    p.add_argument("--threshold", type=int, default=50,
                   help="alert when |GitHub-open minus DB-open| exceeds this")
    p.add_argument("--source", default="cli")
    p.add_argument("--branch", default="")
    p.add_argument("--sha", default="")
    p.add_argument("--title", default="")
    p.add_argument("--body", default="")
    p.add_argument("--body-file", default="")
    p.add_argument("--repo", default="")
    p.add_argument("--worktree", default="")
    p.add_argument("--job-id", type=int, default=None)
    p.add_argument("--base", default="main")
    p.add_argument("--note", default="")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.held:
        return 0 if is_held() else 1
    if args.pr_status:
        print(json.dumps(pr_status(), indent=1)); return 0
    if args.zombies:
        print(json.dumps(reconcile_zombies(dry_run=args.dry_run), indent=1))
        return 0
    if args.reconcile:
        state_dir = Path(os.environ.get(
            "CIOS_STATE_DIR", HOME / "cios/state"))
        try:
            report = reconcile_with_github(
                dry_run=args.dry_run, threshold=args.threshold,
                state_file=state_dir / "pr-reconcile.json",
                alert_file=state_dir / "pr-reconcile-alert.json")
        except RuntimeError as e:
            print("reconcile STOPPED: %s" % e)
            return 3
        summary = dict(report)
        summary["residual"] = {
            k: (v[:20] if isinstance(v, list) else v)
            for k, v in report["residual"].items()}
        summary["missing_from_github"] = report["missing_from_github"][:20]
        print(json.dumps(summary, indent=1))
        return 2 if report["alert"] else 0
    if args.status or not any((args.queue, args.resume, args.merge, args.held)):
        print(status_line())
        if not any((args.queue, args.resume, args.merge)):
            return 0
    if args.queue:
        body = args.body
        if args.body_file:
            body = Path(args.body_file).read_text(encoding="utf-8", errors="replace")
        rid = queue_ready(
            source=args.source, branch=args.branch, sha=args.sha,
            title=args.title, body=body, repo=args.repo,
            worktree=args.worktree, job_id=args.job_id,
            base=args.base, note=args.note,
        )
        print("queued id=%s %s %s" % (rid, args.source, args.branch))
        return 0
    if args.resume:
        print(resume_batch())
        return 0
    if args.merge:
        print(merge_green())
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
