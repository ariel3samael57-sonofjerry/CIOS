#!/usr/bin/env python3
"""Cron heartbeat, stale-lock cleaner, and overdue-job checks for CIOS.

Used by health-watchdog (every 15 min) and tested by test-cios-cron-watch.py.
Jobs with runner=systemd are monitored via heartbeats, logs, and
cios-scheduler state; they are never cron-caught-up (the timer's
Persistent=true is the catch-up).
Never starts live trading, never touches keys/.env/wallets/PaperGuard.
"""
from __future__ import annotations

import json
import os
import time
import subprocess
from datetime import datetime, timezone
from pathlib import Path

CIOS = Path(os.environ.get("CIOS", "/home/ec2-user/cios"))
STATE = Path(os.environ.get("STATE", str(CIOS / "state")))
OUT = Path(os.environ.get("OUT", str(CIOS / "out")))
HBDIR = STATE / "cron-heartbeat"
LOCKDIR = Path(os.environ.get("LOCKDIR", str(STATE / "locks")))
REPORTS = OUT / "reports"
ADMIN_LOG = Path(os.environ.get("ADMIN_LOG", str(OUT / "admin" / "admin.log")))
CRON_WATCH_LOG = OUT / "admin" / "cron-watch.log"
STATUS_PATH = HBDIR / "STATUS.md"
REPORT_SNIPPET = REPORTS / "cron-heartbeat.md"
WRAP = CIOS / "bin" / "cron-wrap"

# Catch-up only for short, frequent, flock-protected jobs. Heavy nightly
# jobs are flagged but never started off-schedule (t3.micro CPU budget).
JOBS = [
    # Grok-owned crontab
    {"name": "lang-sync", "runner": "cron", "owner": "grok", "every": 6 * 3600, "grace": 90 * 60,
     "paths": [OUT / "lang_sync_last_run.md", OUT / "lang-sync" / "cron.log"],
     "locks": [OUT / "lang-sync" / "lang-sync.lock", LOCKDIR / "wrap-lang-sync.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/lang-sync.sh"]},
    {"name": "evolve", "runner": "cron", "owner": "grok", "every": 24 * 3600, "grace": 90 * 60,
     "paths": [OUT / "evolve-cron.log"],
     "locks": [CIOS / "evolve" / "evolve.lock", LOCKDIR / "wrap-evolve.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/evolve-cron.sh"],
     "note": "1x/day 02:15 ET until Muse Phase 2 migrates to 00:15/06:15/12:15/18:15"},
    {"name": "dev-cycle", "runner": "systemd", "owner": "grok", "every": 20 * 60, "grace": 10 * 60,
     "paths": [OUT / "cios-queue" / "cycle.log"],
     "locks": [Path("/tmp/cios-dev-cycle.lock"), LOCKDIR / "wrap-dev-cycle.lock", LOCKDIR / "sched-checkout.lock"],
     "catchup": True, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/cios-dev-cycle"],
     "wrap_timeout": "55m", "wrap_lock": "/tmp/cios-dev-cycle.lock"},
    {"name": "health-watchdog", "runner": "cron", "owner": "shared", "every": 15 * 60, "grace": 10 * 60,
     "paths": [OUT / "admin" / "health-watchdog.cron.log", STATE / "health.json"],
     "locks": [LOCKDIR / "health-watchdog.lock", LOCKDIR / "wrap-health-watchdog.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/health-watchdog.sh"]},
    {"name": "queue-scores", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 60 * 60,
     "paths": [OUT / "cios-queue" / "scheduler-last.md", OUT / "cios-queue" / "scheduler.log"],
     "locks": [CIOS / "queue" / "scores.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/queue-scores"]},
    {"name": "queue-planner", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 60 * 60,
     "paths": [OUT / "cios-queue" / "planner-last.md", OUT / "cios-queue" / "planner.log"],
     "locks": [CIOS / "queue" / "planner.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/queue-planner"]},
    {"name": "daily-summary", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 60 * 60,
     "paths": [OUT / "admin" / "daily-summary.cron.log"],
     "locks": [LOCKDIR / "daily-summary.lock", LOCKDIR / "sched-drive.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/daily-summary.sh"]},
    {"name": "nightly-sync", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 60 * 60,
     "paths": [OUT / "admin" / "nightly-sync.log"],
     "locks": [LOCKDIR / "cios-nightly-sync.lock", LOCKDIR / "sched-drive.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/cios-nightly-sync"]},
    {"name": "self-improve", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 60 * 60,
     "paths": [OUT / "self-improve" / "cron.log"],
     "locks": [Path("/tmp/cios-self-improve.lock"), LOCKDIR / "wrap-self-improve.lock", LOCKDIR / "sched-checkout.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/cios-self-improve"]},
    {"name": "postmortem", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 60 * 60,
     "paths": [OUT / "postmortem" / "cron.log"],
     "locks": [Path("/tmp/cios-postmortem.lock"), LOCKDIR / "sched-kraken.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/krakenbot-postmortem"]},
    {"name": "report-drive", "runner": "systemd", "owner": "grok", "every": 3 * 3600, "grace": 45 * 60,
     "paths": [OUT / "reports" / "cron.log", OUT / "reports" / "report-drive.log"],
     "locks": [LOCKDIR / "cios-report-drive.lock", LOCKDIR / "sched-drive.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/cios-report-drive"]},
    {"name": "research", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 90 * 60,
     "paths": [OUT / "krakenbot-research" / "research.log"],
     "locks": [Path("/tmp/cios-krakenbot-research.lock"), LOCKDIR / "sched-kraken.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/krakenbot-research"]},
    {"name": "self-dev", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 90 * 60,
     "paths": [OUT / "krakenbot-self-dev" / "cron.log"],
     "locks": [Path("/tmp/krakenbot-self-dev.lock"), LOCKDIR / "wrap-self-dev.lock", LOCKDIR / "sched-checkout.lock"],
     "catchup": False, "require_last": False,
     "command": ["/home/ec2-user/cios/bin/krakenbot-self-dev"]},
    {"name": "self-dev-watch", "runner": "systemd", "owner": "grok", "every": 30 * 60, "grace": 10 * 60,
     "paths": [OUT / "krakenbot-self-dev" / "watch.log", Path("/tmp/krakenbot-self-dev-watch.lock")],
     "locks": [Path("/tmp/krakenbot-self-dev-watch.lock"), LOCKDIR / "wrap-self-dev-watch.lock"],
     "catchup": True, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/krakenbot-self-dev", "--watch"],
     "wrap_timeout": "5m", "wrap_lock": str(LOCKDIR / "wrap-self-dev-watch.lock")},
    {"name": "intel-web", "runner": "systemd", "owner": "grok", "every": 6 * 3600, "grace": 60 * 60,
     "paths": [OUT / "krakenbot-intel" / "intel.log"],
     "locks": [Path("/tmp/krakenbot-intel.lock"), LOCKDIR / "sched-kraken.lock"],
     "catchup": False, "require_last": True,
     "command": ["/home/ec2-user/cios/bin/krakenbot-intel", "web"]},
    {"name": "intel-macro", "runner": "systemd", "owner": "grok", "every": 24 * 3600, "grace": 90 * 60,
     "paths": [OUT / "krakenbot-intel" / "intel.log"],
     "locks": [Path("/tmp/krakenbot-intel.lock"), LOCKDIR / "sched-kraken.lock"],
     "catchup": False, "require_last": False,
     "command": ["/home/ec2-user/cios/bin/krakenbot-intel", "macro"]},
    # Muse-owned: monitor only, never catch-up or edit crontab
    {"name": "collab-sync", "runner": "cron", "owner": "muse", "every": 30 * 60, "grace": 15 * 60,
     "paths": [OUT / "collab-sync.log"],
     "locks": [Path("/tmp/cios-collab-sync.lock")],
     "catchup": False, "require_last": True,
     "command": None},
    {"name": "ai-evolution", "runner": "cron", "owner": "muse", "every": 7 * 24 * 3600, "grace": 6 * 3600,
     "paths": [OUT / "ai-evolution" / "cron.log"],
     "locks": [Path("/tmp/ai-lang-evolution.lock")],
     "catchup": False, "require_last": False,
     "command": None},
    {"name": "journal-rotate", "runner": "systemd", "owner": "muse", "every": 24 * 3600, "grace": 90 * 60,
     "paths": [OUT / "journal-rotate.log"],
     "locks": [],
     "catchup": False, "require_last": False,
     "command": None},
    {"name": "backup-prune", "runner": "systemd", "owner": "muse", "every": 24 * 3600, "grace": 90 * 60,
     "paths": [OUT / "admin" / "backup-prune.cron.log"],
     "locks": [LOCKDIR / "backup-prune.lock", LOCKDIR / "sched-drive.lock"],
     "catchup": False, "require_last": False,
     "command": None},
    {"name": "security-update", "runner": "systemd", "owner": "muse", "every": 7 * 24 * 3600, "grace": 6 * 3600,
     "paths": [OUT / "admin" / "security-update.cron.log"],
     "locks": [LOCKDIR / "security-update.lock"],
     "catchup": False, "require_last": False,
     "command": None},
    {"name": "cost-check", "runner": "systemd", "owner": "muse", "every": 30 * 24 * 3600, "grace": 24 * 3600,
     "paths": [OUT / "admin" / "cost-check.cron.log"],
     "locks": [LOCKDIR / "cost-check.lock"],
     "catchup": False, "require_last": False,
     "command": None},
]

# Known pid files that are safe to drop if the process is gone.
PID_FILES = [
    OUT / "test-all-run.pid",
]


def now_et_ts(ts: float | None = None) -> str:
    if ts is None:
        ts = time.time()
    return datetime.fromtimestamp(ts).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")


def log(msg: str, path: Path = CRON_WATCH_LOG) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write("%s %s\n" % (now_et_ts(), msg))


def parse_heartbeat(path: Path) -> dict | None:
    if not path.is_file():
        return None
    data = {}
    try:
        for line in path.read_text().splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip()
    except OSError:
        return None
    if not data:
        return None
    for key in ("started", "ended", "exit"):
        if key in data:
            try:
                data[key] = int(data[key])
            except (TypeError, ValueError):
                pass
    return data


def latest_path_mtime(paths) -> tuple[float, str | None]:
    last = 0.0
    last_path = None
    for p in paths:
        p = Path(p)
        try:
            if p.exists():
                m = p.stat().st_mtime
                if m > last:
                    last, last_path = m, str(p)
        except OSError:
            continue
    return last, last_path


def lock_held(path: Path) -> bool | None:
    """Return True if another process holds an flock on path, False if not, None on error."""
    path = Path(path)
    if not path.exists():
        return False
    try:
        # Open a private fd and try a non-blocking exclusive lock, then drop it.
        # If it fails, someone else holds the lock.
        fd = os.open(str(path), os.O_RDWR)
        try:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
            return False
        except OSError:
            return True
        finally:
            os.close(fd)
    except OSError:
        return None


def process_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def clean_stale_locks(now: float | None = None, last_by_job: dict | None = None) -> list[dict]:
    """Drop dead pid files. Flock files are left in place (kernel releases the lock).

    Reports a held lock only when the *job* last ran more than 2x its cadence
    ago. Lock-file mtime is ignored: flock(1) often leaves mtime at creation,
    and a lock is legitimately held when the job starts on the same minute as
    this check.
    """
    now = now or time.time()
    last_by_job = last_by_job or {}
    actions = []
    for pidf in PID_FILES:
        try:
            if not pidf.is_file():
                continue
            raw = pidf.read_text().strip().split()[0]
            pid = int(raw)
        except (OSError, ValueError, IndexError):
            continue
        if process_alive(pid):
            continue
        try:
            pidf.unlink()
            actions.append({"kind": "removed_stale_pidfile", "path": str(pidf), "pid": pid})
            log("removed stale pid file %s (pid %s dead)" % (pidf, pid))
        except OSError as e:
            actions.append({"kind": "pidfile_remove_failed", "path": str(pidf), "error": str(e)})
    seen = set()
    for job in JOBS:
        for lp in job.get("locks") or []:
            lp = Path(lp)
            key = str(lp)
            if key in seen:
                continue
            seen.add(key)
            if not lp.exists():
                continue
            held = lock_held(lp)
            if held is not True:
                continue
            last = last_by_job.get(job["name"], 0.0) or 0.0
            age = int(now - last) if last else None
            limit = int(job["every"]) * 2
            if age is None or age > max(limit, 3600):
                rec = {"kind": "lock_held_overdue", "job": job["name"],
                       "path": str(lp), "age_s": age}
                actions.append(rec)
                log("lock held overdue: %s %s age=%ss" % (job["name"], lp, age))
    return actions


def scheduler_last_run(name: str) -> tuple[float, str | None]:
    """Last actual run from cios-scheduler state.json (OK/TIMEOUT/FAILED only)."""
    path = STATE / "scheduler" / "state.json"
    try:
        data = json.loads(path.read_text())
        entry = (data.get("jobs") or {}).get(name) or {}
        outcome = (entry.get("last_outcome") or "").upper()
        if outcome not in ("OK", "TIMEOUT", "FAILED"):
            return 0.0, None
        finished = entry.get("last_finished_at")
        if not finished:
            return 0.0, None
        dt = datetime.strptime(finished, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        return dt.timestamp(), "scheduler:%s" % outcome.lower()
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return 0.0, None


def job_last_run(job: dict) -> tuple[float, str | None, dict | None]:
    """Return (mtime, source, heartbeat_or_none). Newest of heartbeat, logs, scheduler state."""
    hb = parse_heartbeat(HBDIR / job["name"])
    last, path = latest_path_mtime(job.get("paths") or [])
    src = path
    sched_ts, sched_src = scheduler_last_run(job["name"])
    if sched_ts and sched_ts > last:
        last, src = sched_ts, sched_src
    if hb and isinstance(hb.get("ended"), int) and hb["ended"] > 0:
        # A skip due to lock does not count as a new run for staleness
        # of the *previous* run, but it does show the wrapper is alive.
        ended = hb["ended"]
        hb_src = "heartbeat:%s" % (hb.get("status") or "unknown")
        if ended >= last:
            return float(ended), hb_src, hb
    if last:
        return last, src, hb
    return 0.0, None, hb


def evaluate_job(job: dict, now: float) -> dict:
    last, source, hb = job_last_run(job)
    age = (now - last) if last else None
    every = int(job["every"])
    grace = int(job["grace"])
    stale = False
    pending = False
    if last:
        stale = age is not None and age > (every + grace)
    elif job.get("require_last"):
        stale = True
    else:
        pending = True
    overdue_2x = bool(last and age is not None and age > (2 * every))
    rec = {
        "name": job["name"],
        "owner": job["owner"],
        "runner": job.get("runner") or "cron",
        "path": source,
        "last": now_et_ts(last) if last else None,
        "age_s": int(age) if age is not None else None,
        "expected_every_s": every,
        "stale": stale,
        "pending": pending,
        "overdue_2x": overdue_2x,
        "catchup": bool(job.get("catchup")),
        "heartbeat": ({"status": hb.get("status"), "exit": hb.get("exit"),
                       "when": hb.get("when")} if hb else None),
    }
    if job.get("note"):
        rec["note"] = job["note"]
    return rec


def should_catchup(job: dict, rec: dict) -> bool:
    if job.get("owner") == "muse":
        return False
    if rec["name"] == "health-watchdog":
        return False
    if job.get("runner") == "systemd":
        return False
    if not job.get("catchup") or not rec.get("overdue_2x"):
        return False
    if rec.get("pending"):
        return False
    if not job.get("command"):
        return False
    return True


def load_guard_ok() -> bool:
    guard = CIOS / "bin" / "cios-load-guard"
    if not guard.is_file():
        return True
    try:
        r = subprocess.run(["python3", str(guard)], capture_output=True, text=True, timeout=15)
        return r.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def run_catchup(job: dict) -> dict:
    cmd = list(job["command"])
    wrap = WRAP
    timeout = job.get("wrap_timeout") or "10m"
    lock = job.get("wrap_lock") or str(LOCKDIR / ("wrap-%s.lock" % job["name"]))
    if wrap.is_file() and os.access(wrap, os.X_OK):
        cmd = [str(wrap), job["name"], timeout, lock, "--"] + cmd
    log("catchup starting %s: %s" % (job["name"], " ".join(cmd)))
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15 * 60)
        rec = {"job": job["name"], "ok": r.returncode == 0, "exit": r.returncode,
               "stdout_tail": (r.stdout or "")[-500:], "stderr_tail": (r.stderr or "")[-500:]}
    except subprocess.TimeoutExpired:
        rec = {"job": job["name"], "ok": False, "exit": 124, "stdout_tail": "", "stderr_tail": "catchup wrapper timed out"}
    except OSError as e:
        rec = {"job": job["name"], "ok": False, "exit": 1, "stdout_tail": "", "stderr_tail": str(e)}
    log("catchup finished %s exit=%s" % (job["name"], rec.get("exit")))
    return rec


def write_status(cron: dict, lock_actions: list, catchups: list, now: float) -> None:
    HBDIR.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    stale = [n for n, r in cron.items() if r.get("stale")]
    overdue = [n for n, r in cron.items() if r.get("overdue_2x")]
    pending = [n for n, r in cron.items() if r.get("pending")]
    lines = [
        "# CIOS cron heartbeat",
        "",
        "Updated: %s" % now_et_ts(now),
        "",
        "Stale: %s" % (", ".join(stale) if stale else "none"),
        "Overdue >2x cadence: %s" % (", ".join(overdue) if overdue else "none"),
        "Pending (no run yet, not flagged): %s" % (", ".join(pending) if pending else "none"),
        "",
        "| Job | Owner | Via | Last | Age | Every | Status |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, rec in cron.items():
        age = rec.get("age_s")
        age_s = ("%ds" % age) if age is not None else "-"
        if rec.get("stale"):
            st = "STALE"
        elif rec.get("pending"):
            st = "pending"
        elif rec.get("overdue_2x"):
            st = "overdue"
        else:
            st = "ok"
        hb = rec.get("heartbeat") or {}
        if hb.get("status") and hb.get("status") not in ("ok", None):
            st = "%s (%s)" % (st, hb["status"])
        lines.append("| %s | %s | %s | %s | %s | %ss | %s |" % (
            name, rec.get("owner"), rec.get("runner") or "cron",
            rec.get("last") or "never", age_s,
            rec.get("expected_every_s"), st))
    if lock_actions:
        lines.extend(["", "## Lock cleaner", ""])
        for a in lock_actions:
            lines.append("- %s" % json.dumps(a, sort_keys=True))
    if catchups:
        lines.extend(["", "## Catch-up runs", ""])
        for c in catchups:
            lines.append("- %s exit=%s" % (c.get("job"), c.get("exit")))
    text = "\n".join(lines) + "\n"
    tmp = STATUS_PATH.with_suffix(".tmp")
    tmp.write_text(text)
    os.replace(tmp, STATUS_PATH)
    # Drive report path: cios-report-drive already copies out/reports/* dated
    # files and reads health.json. This snippet sits beside LATEST.md (we never
    # overwrite LATEST.md) so the next report-drive cycle can pick it up, and
    # operators can rclone it additively.
    rtmp = REPORT_SNIPPET.with_suffix(".tmp")
    rtmp.write_text(text)
    os.replace(rtmp, REPORT_SNIPPET)


def check(now: float | None = None, do_catchup: bool = True) -> dict:
    """Run lock cleaner + staleness check + optional catch-up.

    Returns a dict with `cron` (per-job records), `lock_actions`, `catchups`,
    and `incidents` (list of {kind, detail}).
    """
    now = now or time.time()
    cron = {}
    incidents = []
    catchups = []
    last_by_job = {}
    for job in JOBS:
        rec = evaluate_job(job, now)
        cron[job["name"]] = rec
        src = rec.get("path") or ""
        if rec.get("age_s") is not None and rec.get("last") and not src.endswith(".lock"):
            last_by_job[job["name"]] = now - rec["age_s"]
    lock_actions = clean_stale_locks(now=now, last_by_job=last_by_job)
    for job in JOBS:
        rec = cron[job["name"]]
        if rec["stale"]:
            detail = "%s last ran %s ago (expected every %ss, owner=%s)" % (
                job["name"],
                ("%ss" % rec["age_s"]) if rec["age_s"] is not None else "never",
                rec["expected_every_s"],
                job["owner"],
            )
            incidents.append({"kind": "cron_stale", "detail": detail, "job": job["name"], "owner": job["owner"]})
        elif rec.get("overdue_2x"):
            incidents.append({
                "kind": "cron_overdue",
                "detail": "%s overdue >2x cadence (age %ss, every %ss, owner=%s)" % (
                    job["name"], rec["age_s"], rec["expected_every_s"], job["owner"]),
                "job": job["name"],
                "owner": job["owner"],
            })
        if rec.get("heartbeat") and rec["heartbeat"].get("status") == "timeout":
            # Surface a hanging/timeout job even when it is not stale.
            incidents.append({
                "kind": "cron_timeout",
                "detail": "%s last wrapper run timed out" % job["name"],
                "job": job["name"],
                "owner": job["owner"],
            })

    if do_catchup:
        due = [j for j in JOBS if should_catchup(j, cron[j["name"]])]
        if due and not load_guard_ok():
            log("catchup skipped: load guard")
            for j in due:
                catchups.append({"job": j["name"], "ok": False, "exit": None, "skipped": "load_guard"})
        else:
            for j in due:
                # Re-check lock so we never start a second copy.
                held = any(lock_held(Path(lp)) is True for lp in (j.get("locks") or []))
                if held:
                    log("catchup skipped %s: lock held" % j["name"])
                    catchups.append({"job": j["name"], "ok": False, "exit": None, "skipped": "lock_held"})
                    continue
                catchups.append(run_catchup(j))
                # Refresh the job record after a catch-up attempt.
                cron[j["name"]] = evaluate_job(j, time.time())

    for a in lock_actions:
        if a.get("kind") == "lock_held_overdue":
            incidents.append({"kind": "cron_lock_held", "detail": "%s lock held %ss: %s" % (
                a.get("job"), a.get("age_s"), a.get("path")), "job": a.get("job")})
        elif a.get("kind") == "removed_stale_pidfile":
            incidents.append({"kind": "stale_pidfile_removed", "detail": "removed %s (pid %s dead)" % (
                a.get("path"), a.get("pid"))})

    write_status(cron, lock_actions, catchups, now)
    return {
        "cron": cron,
        "lock_actions": lock_actions,
        "catchups": catchups,
        "incidents": incidents,
    }


if __name__ == "__main__":
    import sys
    os.environ.setdefault("TZ", "America/New_York")
    if hasattr(time, "tzset"):
        time.tzset()
    result = check(do_catchup="--no-catchup" not in sys.argv)
    stale = [k for k, v in result["cron"].items() if v.get("stale")]
    print(json.dumps({
        "stale": stale,
        "overdue_2x": [k for k, v in result["cron"].items() if v.get("overdue_2x")],
        "catchups": result["catchups"],
        "lock_actions": result["lock_actions"],
        "incident_count": len(result["incidents"]),
    }, indent=2, sort_keys=True))
