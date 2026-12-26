#!/usr/bin/env python3
"""CIOS job watchdog layer: coverage + failure alerting for every scheduled job.

Runs from ubuntu-health-watchdog.sh (cron */15, supervisor of last resort).
Covers:
  - every job in /root/cios/scheduler/schedule.ini (managed timers via
    scheduler state.json + run records; managed=no cron jobs via log
    freshness),
  - long-running services (xAI burn, security monitor, control dashboard;
    cios-agent + paper bot stay with the health watchdog's own checks).

Alerting (Telegram via tg-notify, rest-shield respected):
  - Terminal FAILED/TIMEOUT/LOST already alert once via cios-scheduler's
    notify_failure. This layer adds what that misses:
      * MISSED streaks (>=3 consecutive load-gate/mutex misses),
      * staleness (no run recorded by the expected fire time + grace),
      * stuck RUNNING records,
      * recurring failures (consecutive_failures >= 2),
      * cron-resident lane stalls (log freshness),
      * watched services down.
  - Dedupe: state file remembers each alerted signature; the same
    signature re-alerts at most once per 24h, worded as recurring.
    A cleared condition removes the signature (recovery is silent).

Modes:
  (default)      run checks, write coverage + incidents files, send alerts
  --dry-run      run checks, print incidents, send nothing, write nothing
  --test-alert   send one clearly-labeled TEST alert and exit
  --coverage     print the coverage table and exit
"""
from __future__ import annotations

import argparse
import configparser
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

CIOS = Path(os.environ.get("CIOS") or "/root/cios")
SCHEDULE_INI = CIOS / "scheduler" / "schedule.ini"
STATE_JSON = CIOS / "state" / "scheduler" / "state.json"
RUNS_DIR = CIOS / "state" / "scheduler" / "runs"
WATCH_STATE = CIOS / "state" / "job-watch-state.json"
COVERAGE_JSON = CIOS / "state" / "job-watch-coverage.json"
INCIDENTS_TXT = CIOS / "state" / "job-watch-incidents.txt"
TG_NOTIFY = CIOS / "bin" / "tg-notify"
LOG = CIOS / "out" / "admin" / "job-watch.log"

ET = None
try:
    from zoneinfo import ZoneInfo
    ET = ZoneInfo("America/New_York")
except Exception:
    ET = timezone.utc

SERVICES = [
    # (unit, label, attempt_restart) — SYSTEM units (2026-12-06 fix:
    # previous targets cios-xai-burn/cios-security-monitor/
    # cios-control-dashboard do not exist; burn runs via scheduler
    # lanes + xai-burn-watch, security via scheduler job
    # security-interpreter — both covered by the job checks above).
    ("cios-agent.service", "Telegram agent", True),
    ("krakenbot-paper.service", "Kraken paper bot", True),
    ("ssh.service", "sshd (mesh-only)", False),
    ("fail2ban.service", "fail2ban", True),
]

CRON_LOG_CHECKS = {
    # managed=no jobs: log freshness thresholds (seconds)
    "priority-cycle": 25 * 60,
    "mesh-cycle": 10 * 60,
}

MISSED_STREAK_MIN = 3
REALERT_AFTER_S = 24 * 3600


def log(msg: str) -> None:
    line = datetime.now(ET).strftime("%Y-%m-%d %H:%M:%S %Z") + " job-watch: " + msg
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(line + "\n")
    except OSError:
        pass
    print(line, flush=True)


def parse_cron_field(field: str, lo: int, hi: int) -> set[int] | None:
    field = field.strip().lower()
    if field == "*":
        return None
    names = {"sun": 0, "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6,
             "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
             "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
    values: set[int] = set()
    for part in field.split(","):
        part = part.strip()
        step = 1
        if "/" in part:
            base, step_s = part.split("/", 1)
            step = int(step_s)
        else:
            base = part
        if base == "*":
            start, end = lo, hi
        elif "-" in base:
            a, b = base.split("-", 1)
            start, end = int(names.get(a, a)), int(names.get(b, b))
        else:
            start = end = int(names.get(base, base))
        values.update(range(start, end + 1, step))
    return values


def parse_cron(expr: str) -> dict:
    minute, hour, dom, month, dow = expr.split()
    cron = {
        "minute": parse_cron_field(minute, 0, 59),
        "hour": parse_cron_field(hour, 0, 23),
        "dom": parse_cron_field(dom, 1, 31),
        "month": parse_cron_field(month, 1, 12),
        "dow": parse_cron_field(dow, 0, 7),
    }
    if cron["dow"] is not None and 7 in cron["dow"]:
        cron["dow"].discard(7)
        cron["dow"].add(0)
    return cron


def day_matches(cron: dict, day) -> bool:
    # AND semantics, matching systemd OnCalendar (what actually fires).
    if cron["month"] is not None and day.month not in cron["month"]:
        return False
    if cron["dom"] is not None and day.day not in cron["dom"]:
        return False
    if cron["dow"] is not None:
        cron_dow = (day.weekday() + 1) % 7  # Mon=1..Sun=0
        if cron_dow not in cron["dow"]:
            return False
    return True


def fire_times(cron: dict, now: datetime, days_back: int = 45) -> list[datetime]:
    """Fire datetimes (ET) in the last `days_back` days, newest last."""
    hours = sorted(cron["hour"]) if cron["hour"] is not None else list(range(24))
    minutes = sorted(cron["minute"]) if cron["minute"] is not None else list(range(60))
    fires: list[datetime] = []
    today = now.date()
    for back in range(days_back, -1, -1):
        day = today - timedelta(days=back)
        if not day_matches(cron, day):
            continue
        for h in hours:
            for m in minutes:
                dt = datetime(day.year, day.month, day.day, h, m, tzinfo=ET)
                if dt <= now:
                    fires.append(dt)
        if len(fires) > 4000:  # every-minute jobs: only the tail matters
            fires = fires[-500:]
    return fires


def period_and_expected(expr: str, now: datetime) -> tuple[float | None, datetime | None]:
    """(median period seconds, most recent expected fire) for a cron expr."""
    try:
        cron = parse_cron(expr)
    except Exception:
        return None, None
    fires = fire_times(cron, now)
    if not fires:
        return None, None
    expected_last = fires[-1]
    if len(fires) >= 2:
        gaps = sorted((fires[i] - fires[i - 1]).total_seconds() for i in range(1, len(fires)))
        period = gaps[len(gaps) // 2]
    else:
        period = 30 * 86400.0
    return period, expected_last


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def parse_iso(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def recent_outcomes(job: str, limit: int = 6) -> list[str]:
    d = RUNS_DIR / job
    if not d.is_dir():
        return []
    files = sorted(d.glob("*.json"), reverse=True)[:limit]
    out = []
    for f in files:
        rec = load_json(f, {})
        out.append((rec.get("outcome") or "").upper())
    return out


def send_alert(text: str, dedupe_key: str, kind: str = "alert", force: bool = False) -> bool:
    if not TG_NOTIFY.is_file():
        log("tg-notify missing; cannot alert")
        return False
    env = dict(os.environ)
    env.setdefault("HOME", "/root")
    env.setdefault("CIOS", str(CIOS))
    env.setdefault("TZ", "America/New_York")
    cmd = [str(TG_NOTIFY), "--kind", kind, "--dedupe", dedupe_key]
    if force:
        cmd.append("--force")
    cmd.append(text)
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
        ok = proc.returncode == 0
        log(f"alert {'sent' if ok else 'FAILED'} dedupe={dedupe_key} rc={proc.returncode}")
        return ok
    except Exception as exc:
        log(f"alert error: {type(exc).__name__}")
        return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--test-alert", action="store_true")
    ap.add_argument("--coverage", action="store_true")
    args = ap.parse_args()

    now = datetime.now(ET)
    now_ts = now.timestamp()

    if args.test_alert:
        text = ("TEST - CIOS job watchdog test alert. This is a test of the "
                "scheduler failure-alert path (Phase 2 timer migration). "
                "No job has failed; no action needed.")
        ok = send_alert(text, f"jobwatch-test-{now.strftime('%Y%m%d%H%M')}",
                        kind="test", force=True)
        print("TEST alert delivered" if ok else "TEST alert FAILED")
        return 0 if ok else 1

    cfg = configparser.ConfigParser(inline_comment_prefixes=(";", "#"))
    cfg.read(str(SCHEDULE_INI))
    sched_state = load_json(STATE_JSON, {}).get("jobs", {})
    watch_state = load_json(WATCH_STATE, {})
    first_seen = watch_state.setdefault("_first_seen", {})
    alerted = watch_state.setdefault("_alerted", {})

    coverage = []
    incidents: list[tuple[str, str, str]] = []  # (job, signature, message)

    for job in sorted(cfg.sections()):
        schedule = cfg.get(job, "schedule", fallback="").strip()
        managed = cfg.get(job, "managed", fallback="yes").strip().lower() in ("yes", "true", "1")
        owner = cfg.get(job, "owner", fallback="?").strip()
        period, expected_last = period_and_expected(schedule, now)
        entry = sched_state.get(job, {})
        last_outcome = (entry.get("last_outcome") or "").upper()
        last_finished = parse_iso(entry.get("last_finished_at"))
        last_started = parse_iso(entry.get("last_started_at"))
        status = entry.get("status") or ""
        consec_fail = entry.get("consecutive_failures") or 0
        verdict = "ok"
        detail = last_outcome or "no runs yet"

        if job not in first_seen:
            first_seen[job] = now_ts
        seen_age = now_ts - float(first_seen[job])

        if managed:
            # Stuck RUNNING (scheduler marks LOST on next tick; flag early).
            if status == "running" and last_started is not None:
                timeout_s = 3600
                try:
                    t = cfg.get(job, "timeout", fallback="60m").strip()
                    timeout_s = int(t[:-1]) * (3600 if t.endswith("h") else 60 if t.endswith("m") else 1)
                except Exception:
                    pass
                running_for = now_ts - last_started.timestamp()
                if running_for > timeout_s + 900:
                    verdict = "stuck"
                    incidents.append((job, f"{job}:stuck:{entry.get('last_started_at')}",
                                      f"job {job} stuck RUNNING for {int(running_for // 60)} min "
                                      f"(timeout {timeout_s // 60} min)"))
            # Recurring failures.
            if last_outcome in ("FAILED", "TIMEOUT", "LOST") and consec_fail >= 2:
                verdict = "failing"
                incidents.append((job, f"{job}:failed:{entry.get('last_exit_code')}",
                                  f"job {job} {last_outcome} x{consec_fail} consecutive "
                                  f"(exit {entry.get('last_exit_code')}: {entry.get('last_reason', '')[:140]})"))
            elif last_outcome in ("FAILED", "TIMEOUT", "LOST"):
                verdict = "failed-once"  # scheduler notify_failure already alerted
            # MISSED streak.
            outcomes = recent_outcomes(job)
            streak = 0
            for o in outcomes:
                if o == "MISSED":
                    streak += 1
                else:
                    break
            if streak >= MISSED_STREAK_MIN:
                verdict = "missed-streak"
                incidents.append((job, f"{job}:missed-streak",
                                  f"job {job} MISSED {streak} runs in a row "
                                  f"(load gate/mutex; last: {entry.get('last_reason', '')[:140]})"))
            # Staleness: expected a fire, no finish recorded after it (+grace).
            if period and expected_last and status != "running":
                grace = max(1200.0, 0.5 * period)
                ref = last_finished
                # A finish predating this watch's first sight of the job is
                # pre-migration history, not evidence of a current stall:
                # treat it like never-ran (alert only after period+grace
                # of watched silence).
                if ref is not None and ref.timestamp() < float(first_seen[job]) - 60:
                    ref = None
                if ref is None:
                    if seen_age > period + grace:
                        verdict = "stale"
                        incidents.append((job, f"{job}:never-ran",
                                          f"job {job} has never recorded a run "
                                          f"(expected by {expected_last.strftime('%Y-%m-%d %H:%M %Z')})"))
                elif ref < expected_last - timedelta(seconds=grace):
                    # Only stale if the expected fire is not in the future and
                    # the job also missed the fire before it (one miss can be
                    # a load-gate DEFERRED still retrying).
                    if now_ts - ref.timestamp() > period + grace:
                        verdict = "stale"
                        incidents.append((job, f"{job}:stale:{entry.get('last_finished_at')}",
                                          f"job {job} stale: last run {ref.astimezone(ET).strftime('%Y-%m-%d %H:%M %Z')} "
                                          f"({last_outcome or 'none'}), expected fire "
                                          f"{expected_last.strftime('%Y-%m-%d %H:%M %Z')}"))
        else:
            # Cron-resident: log freshness.
            if job == "health-watchdog":
                verdict = "self"
                detail = "watchdog itself (cron */15)"
            else:
                log_path = cfg.get(job, "log", fallback="").strip()
                threshold = CRON_LOG_CHECKS.get(job, 1800)
                try:
                    age = now_ts - Path(log_path).stat().st_mtime
                except OSError:
                    age = None
                if age is None:
                    verdict = "stale"
                    incidents.append((job, f"{job}:log-missing",
                                      f"cron job {job} log missing at {log_path}"))
                elif age > threshold:
                    verdict = "stale"
                    incidents.append((job, f"{job}:log-stale",
                                      f"cron job {job} log is {int(age // 60)} min old "
                                      f"(threshold {threshold // 60} min)"))
                detail = f"log age {int(age // 60)}m" if age is not None else "log missing"

        coverage.append({
            "job": job, "owner": owner, "managed": managed, "schedule": schedule,
            "period_s": period, "last_outcome": last_outcome or None,
            "last_finished_at": entry.get("last_finished_at"),
            "consecutive_failures": consec_fail, "verdict": verdict, "detail": detail,
        })

    # Services.
    for unit, label, restart in SERVICES:
        # These are systemd SYSTEM units.
        try:
            active = subprocess.run(["systemctl", "is-active", "--quiet", unit],
                                    timeout=15).returncode == 0
        except Exception:
            active = False
        verdict = "ok" if active else "down"
        if not active:
            restarted = False
            if restart and not args.dry_run:
                try:
                    subprocess.run(["systemctl", "start", unit], timeout=30,
                                   capture_output=True)
                    restarted = subprocess.run(
                        ["systemctl", "is-active", "--quiet", unit], timeout=15).returncode == 0
                except Exception:
                    restarted = False
            incidents.append((unit, f"{unit}:down",
                              f"service {label} ({unit}) is down"
                              + ("; restarted" if restarted else "; restart failed" if restart else "")))
            verdict = "down-restarted" if restarted else "down"
        coverage.append({"job": unit, "owner": "service", "managed": False,
                         "schedule": "always-on", "period_s": None,
                         "last_outcome": "active" if active else "inactive",
                         "last_finished_at": None, "consecutive_failures": 0,
                         "verdict": verdict, "detail": label})

    if args.coverage:
        print(f"{'job':28} {'src':8} {'last':10} verdict")
        for c in coverage:
            src = "sched" if c["managed"] else ("cron" if c["owner"] != "service" else "svc")
            print(f"{c['job']:28} {src:8} {(c['last_outcome'] or '-'):10} {c['verdict']}  {c['detail']}")
        print(f"total watched: {len(coverage)}")
        return 0

    # Alert dispatch with dedupe + daily re-alert.
    active_sigs = set()
    sent = 0
    for job, sig, message in incidents:
        active_sigs.add(sig)
        rec = alerted.get(sig)
        if args.dry_run:
            print(f"INCIDENT {message}")
            continue
        if rec is None:
            if send_alert(f"CIOS job watchdog: {message}", f"jobwatch-{sig}"):
                alerted[sig] = {"first": now_ts, "last": now_ts, "count": 1}
                sent += 1
        elif now_ts - float(rec.get("last", 0)) >= REALERT_AFTER_S:
            days = max(1, int((now_ts - float(rec.get("first", now_ts))) // 86400))
            if send_alert(f"CIOS job watchdog (still failing, day {days}): {message}",
                          f"jobwatch-{sig}-d{days}"):
                rec["last"] = now_ts
                rec["count"] = int(rec.get("count", 1)) + 1
                sent += 1
    # Clear recovered signatures.
    for sig in list(alerted):
        if sig not in active_sigs:
            del alerted[sig]

    if not args.dry_run:
        WATCH_STATE.write_text(json.dumps(watch_state, indent=1, sort_keys=True))
        COVERAGE_JSON.write_text(json.dumps(
            {"generated_at": now.isoformat(), "jobs": coverage}, indent=1, sort_keys=True))
        INCIDENTS_TXT.write_text("".join(f"job-watch: {m}\n" for _, _, m in incidents))
    log(f"checked {len(coverage)} jobs/services; incidents={len(incidents)} alerts_sent={sent}"
        + (" (dry-run)" if args.dry_run else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
