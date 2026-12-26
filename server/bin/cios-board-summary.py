#!/usr/bin/env python3
"""Daily CIOS board summary.

Writes one plain-language morning summary to the collab board covering
decisions/board notes, queue progress, paper-bot/agent status, and blockers
since the previous board summary. Read-only toward bots, queue, and trading
state. If a source cannot be read, the summary flags the gap instead of
skipping the day.

Usage:
  cios-board-summary.py           # write today's board summary if not posted
  cios-board-summary.py --dry-run # print the summary, write nothing
  cios-board-summary.py --force   # rewrite today's summary
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
CIOS = Path(os.environ.get("CIOS") or "/root/cios")
COLLAB = CIOS / "collab"
STATE = CIOS / "state"
QUEUE_DB = CIOS / "queue" / "queue.db"
STATE_FILE = STATE / "board-summary-state.json"


def now_et() -> datetime:
    return datetime.now(ET)


def fmt_dt(epoch: float | None) -> str:
    if not epoch:
        return "unknown time"
    try:
        return datetime.fromtimestamp(float(epoch), ET).strftime("%Y-%m-%d %H:%M ET")
    except Exception:
        return "unknown time"


def money(v, signed: bool = False) -> str:
    try:
        x = float(v)
    except Exception:
        return "$?"
    if signed:
        return f"+${x:,.2f}" if x >= 0 else f"-${abs(x):,.2f}"
    return f"${x:,.2f}"


def pct(v) -> str:
    try:
        x = float(v)
    except Exception:
        return "?"
    if 0 <= x <= 1:
        x *= 100
    return f"{x:.1f}%"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp-{os.getpid()}")
    tmp.write_text(text)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def read_json(path: Path, gaps: list[str], label: str):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        gaps.append(f"{label}: source missing")
        return None
    except Exception as e:
        gaps.append(f"{label}: unreadable ({type(e).__name__})")
        return None


def read_text(path: Path, gaps: list[str], label: str) -> str | None:
    try:
        return path.read_text(errors="replace")
    except FileNotFoundError:
        gaps.append(f"{label}: source missing")
        return None
    except Exception as e:
        gaps.append(f"{label}: unreadable ({type(e).__name__})")
        return None


def sanitize(text, max_len: int = 240) -> str:
    s = str(text or "")
    if ".env" in s or "cat /" in s:
        return ""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"/(?:root|home|tmp|var|etc)/[^\s)]+", "[path]", s)
    s = re.sub(r"~/[^\s)]+", "[path]", s)
    s = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "[address]", s)
    s = re.sub(r"(?i)\b(token|password|secret|api[_-]?key)\s*[:=]\s*\S+", r"\1=[redacted]", s)
    s = re.sub(r"\b(?:log_dir|next_try_at|sha256|sha)=[^\s]+", "", s)
    s = re.sub(r"\b[0-9a-f]{24,}\b", "[hash]", s, flags=re.I)
    s = s.replace("**", "").replace("__", "")
    s = re.sub(r"\s+", " ", s).strip(" -•\t")
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip() + "…"
    return s


def short_title(title, max_len: int = 96) -> str:
    return sanitize(title, max_len=max_len)


def first_heading(text: str, fallback: str) -> str:
    for ln in text.splitlines():
        ln = ln.strip()
        if ln.startswith("#"):
            return sanitize(ln.lstrip("#"), 120) or fallback
    return fallback


def extract_bullets(text: str, limit: int = 2) -> list[str]:
    keywords = (
        "decision", "decided", "approved", "approval", "verdict", "gate", "hold",
        "merged", "landed", "blocked", "needs", "stage", "shadow", "cap",
        "adam", "not cleared", "cleared", "paper-only", "paper only",
    )
    scored: list[tuple[int, str]] = []
    plain: list[str] = []
    for raw in text.splitlines():
        ln = raw.strip()
        if not (ln.startswith("- ") or ln.startswith("* ") or re.match(r"^\d+[.)]\s+", ln)):
            continue
        ln = re.sub(r"^(?:[-*]|\d+[.)])\s+", "", ln)
        clean = sanitize(ln, 220)
        if not clean:
            continue
        plain.append(clean)
        low = clean.lower()
        score = sum(1 for k in keywords if k in low)
        if score:
            scored.append((score, clean))
    scored.sort(key=lambda x: -x[0])
    chosen = [c for _, c in scored[:limit]]
    if len(chosen) < limit:
        for c in plain:
            if c not in chosen:
                chosen.append(c)
            if len(chosen) >= limit:
                break
    return chosen[:limit]


def load_previous_state(gaps: list[str]) -> dict:
    if not STATE_FILE.exists():
        return {}
    data = read_json(STATE_FILE, gaps, "board summary state")
    return data if isinstance(data, dict) else {}


def seed_since(state: dict, now_epoch: float, gaps: list[str]) -> tuple[float, str]:
    last = state.get("last_run_epoch") if isinstance(state, dict) else None
    try:
        last_f = float(last)
    except Exception:
        last_f = 0.0
    if last_f > 0:
        if last_f <= now_epoch:
            return last_f, f"previous board summary {state.get('last_summary_date') or fmt_dt(last_f)}"
        gaps.append("board summary state timestamp was in the future; reset to last 24 hours")
        return now_epoch - 86400, "last 24 hours (state reset)"
    candidates = []
    try:
        candidates = sorted(COLLAB.glob("daily-summary-*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    except Exception as e:
        gaps.append(f"collab board listing failed ({type(e).__name__})")
    if candidates:
        p = candidates[0]
        return p.stat().st_mtime, f"previous nightly summary {p.name}"
    return now_epoch - 86400, "last 24 hours (no previous summary state found)"


def collab_hashes(output_name: str) -> dict[str, str]:
    hashes: dict[str, str] = {}
    try:
        for p in sorted(COLLAB.glob("*.md")):
            if p.name == output_name:
                continue
            try:
                hashes[p.name] = sha256_file(p)
            except Exception:
                continue
    except Exception:
        pass
    return hashes


def gather_collab(since_epoch: float, state: dict, output_name: str, gaps: list[str]):
    decisions: list[str] = []
    blocker_notes: list[str] = []
    new_count = 0
    forex_lock_count = 0
    auto_failed = 0
    auto_pending = 0
    state_hashes = state.get("collab_hashes") if isinstance(state.get("collab_hashes"), dict) else {}
    try:
        files = sorted(COLLAB.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    except Exception as e:
        gaps.append(f"collab board: unreadable ({type(e).__name__})")
        return decisions, blocker_notes, {"new_notes": 0, "forex_lock_notes": 0}

    notes = []
    for p in files:
        if p.name == output_name or p.name.startswith("daily-summary-") or p.name.startswith("board-summary-"):
            continue
        try:
            mtime = p.stat().st_mtime
            digest = sha256_file(p)
        except Exception:
            continue
        is_new = mtime > since_epoch + 1 or (bool(state_hashes) and state_hashes.get(p.name) != digest)
        if not is_new:
            continue
        new_count += 1
        if p.name.startswith("forex-profit-lock"):
            forex_lock_count += 1
            continue
        text = read_text(p, gaps, f"collab note {p.name}")
        if text is None:
            continue
        if p.name.startswith("grok-auto-report"):
            for ln in text.splitlines():
                if "-> failed" in ln:
                    auto_failed += 1
                elif "-> pending" in ln:
                    auto_pending += 1
            continue
        notes.append((mtime, p, text))

    if forex_lock_count:
        decisions.append(
            f"Forex trailing-lock exemption remained in effect ({forex_lock_count} automated paper-only note"
            f"{'s' if forex_lock_count != 1 else ''} since the last summary; no live-trading change)."
        )
    for _, p, text in notes[:8]:
        title = first_heading(text, p.stem)
        bullets = extract_bullets(text, limit=2)
        if bullets:
            decisions.append(f"{title} ({p.name}): " + "; ".join(bullets))
        else:
            decisions.append(f"{title} ({p.name}) posted.")
    if auto_failed or auto_pending:
        blocker_notes.append(
            f"Grok auto-report recorded {auto_failed} failed and {auto_pending} pending debug-exhaustion item(s) since the last summary."
        )
    return decisions, blocker_notes, {"new_notes": new_count, "forex_lock_notes": forex_lock_count}


def gather_queue(since_epoch: float, gaps: list[str]):
    result = {
        "counts": {},
        "ready_counts": {},
        "landed_distinct": 0,
        "done_distinct": 0,
        "ready_distinct": 0,
        "created_distinct": 0,
        "failed_distinct": 0,
        "landed": [],
        "notable_events": [],
        "needs_review": [],
        "failed": [],
        "blocked": [],
        "review": [],
        "throttle_events": 0,
        "max_event_id": 0,
    }
    if not QUEUE_DB.exists():
        gaps.append("queue database: source missing")
        return result
    try:
        con = sqlite3.connect(f"file:{QUEUE_DB}?mode=ro", uri=True, timeout=30)
    except Exception as e:
        gaps.append(f"queue database: unreadable ({type(e).__name__})")
        return result
    try:
        result["counts"] = {str(s): int(n) for s, n in con.execute("SELECT state, COUNT(*) FROM jobs GROUP BY state")}
        result["ready_counts"] = {str(s): int(n) for s, n in con.execute("SELECT status, COUNT(*) FROM ready_for_pr GROUP BY status")}
        result["max_event_id"] = int(con.execute("SELECT COALESCE(MAX(id),0) FROM events WHERE ts IS NOT NULL").fetchone()[0])

        def distinct_jobs(patterns: list[str], exclude_retired: bool = False) -> int:
            clauses = " OR ".join("lower(e.msg) LIKE ?" for _ in patterns)
            args = [since_epoch] + [f"%{p.lower()}%" for p in patterns]
            # A job retired/superseded after a false 'done' event is not
            # landed work (2026-12-26); exclude it from done/landed only,
            # never from created/failed counts.
            join = " JOIN jobs j ON j.id=e.job_id" if exclude_retired else ""
            excl = " AND j.state NOT IN ('retired','superseded')" if exclude_retired else ""
            return int(con.execute(f"SELECT COUNT(DISTINCT e.job_id) FROM events e{join} WHERE e.ts>=?{excl} AND ({clauses})", args).fetchone()[0])

        result["done_distinct"] = distinct_jobs(["state=done", "state=merged"], exclude_retired=True)
        result["ready_distinct"] = distinct_jobs(["state=ready-for-pr"], exclude_retired=True)
        result["landed_distinct"] = distinct_jobs(["state=done", "state=merged", "state=ready-for-pr"], exclude_retired=True)
        result["created_distinct"] = distinct_jobs(["created state="])
        result["failed_distinct"] = distinct_jobs(["state=failed"])
        result["throttle_events"] = int(con.execute(
            "SELECT COUNT(*) FROM events WHERE ts>=? AND (lower(msg) LIKE '%403%' OR lower(msg) LIKE '%rate limit%' OR lower(msg) LIKE '%throttle%')",
            (since_epoch,),
        ).fetchone()[0])

        seen: set[int] = set()
        for job_id, title, msg, ts in con.execute(
            """
            SELECT e.job_id, j.title, e.msg, e.ts
            FROM events e JOIN jobs j ON j.id=e.job_id
            WHERE e.ts>=? AND j.state NOT IN ('retired','superseded') AND (lower(e.msg) LIKE '%state=done%' OR lower(e.msg) LIKE '%state=merged%' OR lower(e.msg) LIKE '%state=ready-for-pr%')
            ORDER BY e.ts DESC
            LIMIT 80
            """,
            (since_epoch,),
        ):
            if job_id in seen:
                continue
            seen.add(int(job_id))
            state_word = "done" if "state=done" in str(msg).lower() or "state=merged" in str(msg).lower() else "ready-for-PR"
            result["landed"].append(f"#{job_id} {short_title(title)} ({state_word})")
            if len(result["landed"]) >= 10:
                break

        seen_msgs: set[str] = set()
        for job_id, title, msg, ts in con.execute(
            """
            SELECT e.job_id, j.title, e.msg, e.ts
            FROM events e JOIN jobs j ON j.id=e.job_id
            WHERE e.ts>=? AND (
              lower(e.msg) LIKE '%gate verdict%' OR lower(e.msg) LIKE '%hold restored%' OR
              lower(e.msg) LIKE '%approved%' OR lower(e.msg) LIKE '%decision%' OR
              lower(e.msg) LIKE '%promoted%' OR lower(e.msg) LIKE '%rejected%' OR
              lower(e.msg) LIKE '%not cleared%' OR lower(e.msg) LIKE '%cap reached%'
            )
            ORDER BY e.ts DESC
            LIMIT 30
            """,
            (since_epoch,),
        ):
            clean = sanitize(msg, 220)
            if not clean:
                continue
            key = f"{job_id}:{clean.lower()}"
            if key in seen_msgs:
                continue
            seen_msgs.add(key)
            result["notable_events"].append(f"#{job_id} {short_title(title, 72)} — {clean}")
            if len(result["notable_events"]) >= 6:
                break

        def jobs_in(states: list[str], limit: int = 10):
            marks = ",".join("?" for _ in states)
            return [
                f"#{job_id} {short_title(title, 88)}"
                for job_id, title in con.execute(
                    f"SELECT id,title FROM jobs WHERE state IN ({marks}) ORDER BY updated_at DESC LIMIT ?",
                    (*states, limit),
                )
            ]

        result["needs_review"] = jobs_in(["needs-review"], 10)
        result["failed"] = jobs_in(["failed"], 10)
        result["review"] = jobs_in(["review"], 10)
        result["blocked"] = [
            f"#{job_id} {short_title(title, 88)}"
            for job_id, title in con.execute(
                "SELECT id,title FROM jobs WHERE state LIKE 'blocked%' ORDER BY updated_at DESC LIMIT 10"
            )
        ]
    except Exception as e:
        gaps.append(f"queue database: query failed ({type(e).__name__})")
    finally:
        con.close()
    return result


def positions_count(value) -> int:
    if isinstance(value, dict):
        return len(value)
    if isinstance(value, list):
        return len(value)
    return 0


def gather_bots(since_epoch: float, gaps: list[str]):
    lines: list[str] = []
    facts: dict[str, object] = {}

    forex = read_json(STATE / "forexbot-paper-stats.json", gaps, "forex paper stats")
    if isinstance(forex, dict):
        facts["forex_equity"] = forex.get("equity")
        lines.append(
            f"Forex main paper book: equity {money(forex.get('equity'))} ({money(forex.get('pnl_vs_start'), signed=True)} vs start), "
            f"realized {money(forex.get('realized'), signed=True)}, {forex.get('trades', '?')} trades / {forex.get('wins', '?')} wins, "
            f"{positions_count(forex.get('open_positions'))} open; paper-only, live trading off."
        )
    scalp = read_json(STATE / "forexbot-scalp-stats.json", gaps, "forex scalp stats")
    if isinstance(scalp, dict):
        scalp_mode = "enabled, paper mode" if scalp.get("enabled") else f"disabled, mode={scalp.get('mode')}"
        lines.append(
            f"Forex scalp sleeve: equity {money(scalp.get('equity'))}, realized {money(scalp.get('realized'), signed=True)}, "
            f"{scalp.get('trades', '?')} trades / {scalp.get('wins', '?')} wins, {positions_count(scalp.get('open_positions'))} open; "
            f"{scalp_mode}."
        )
    sleeve = read_json(CIOS / "forexbot" / "state" / "shadow-sleeve-state.json", gaps, "forex shadow sleeve state")
    if isinstance(sleeve, dict):
        halted = sleeve.get("halted")
        lines.append(
            f"Forex 3% shadow sleeve: equity {money(sleeve.get('equity', sleeve.get('cash')))}, {sleeve.get('trades', '?')} trades, "
            f"{positions_count(sleeve.get('positions'))} open, margin use {pct(sleeve.get('margin_util'))}, halted={halted if halted else 'no'}."
        )
    kraken = read_json(STATE / "krakenbot-paper-stats.json", gaps, "Kraken paper stats")
    if isinstance(kraken, dict):
        facts["kraken_equity"] = kraken.get("equity")
        lines.append(
            f"Kraken paper book: equity {money(kraken.get('equity'))} ({money(kraken.get('pnl_vs_start'), signed=True)} vs start), "
            f"realized {money(kraken.get('realized'), signed=True)}, fees {money(kraken.get('fees'))}, "
            f"{kraken.get('trades', '?')} trades / {kraken.get('wins', '?')} wins, {positions_count(kraken.get('open_positions'))} open; "
            f"paper-only, live trading off."
        )
    kstocks = read_json(STATE / "krakenbot-stocks-stats.json", gaps, "Kraken stocks stats")
    if isinstance(kstocks, dict):
        lines.append(
            f"Kraken xStocks paper arm: equity {money(kstocks.get('equity'))}, realized {money(kstocks.get('realized'), signed=True)}, "
            f"{kstocks.get('trades', '?')} trades / {kstocks.get('wins', '?')} wins, {positions_count(kstocks.get('open_positions'))} open."
        )

    stage_enabled = (STATE / "cios-agent" / "shadow" / "stage1-enabled").exists()
    models = read_json(STATE / "cios-agent" / "models.json", gaps, "Telegram bot model state")
    default_model = models.get("default") if isinstance(models, dict) else "unknown"
    shadow_count = 0
    executed_true = 0
    guard_fired = 0
    guard_changed = 0
    routed: Counter[str] = Counter()
    shadow_dir = STATE / "shadow-decisions"
    try:
        for p in sorted(shadow_dir.glob("*.jsonl")):
            for ln in p.read_text(errors="replace").splitlines():
                try:
                    rec = json.loads(ln)
                except Exception:
                    continue
                try:
                    ts = float(rec.get("ts_epoch") or 0)
                except Exception:
                    ts = 0
                if ts < since_epoch:
                    continue
                shadow_count += 1
                if rec.get("executed") is True:
                    executed_true += 1
                routed[str(rec.get("routed_to") or "unknown")] += 1
                gf = rec.get("guard_firing") if isinstance(rec.get("guard_firing"), dict) else {}
                if gf.get("fired"):
                    guard_fired += 1
                if gf.get("changed"):
                    guard_changed += 1
    except Exception as e:
        gaps.append(f"Stage 1 shadow decisions: unreadable ({type(e).__name__})")
    agreement = read_json(STATE / "cios-agent" / "shadow" / "agreement.json", gaps, "Stage 1 grading snapshot")
    grading = ""
    if isinstance(agreement, dict):
        roll = agreement.get("rolling_14d") if isinstance(agreement.get("rolling_14d"), dict) else {}
        grading = (
            f" Latest stored eval snapshot ({agreement.get('generated', 'time unknown')}; not live promotion proof): n={roll.get('n', '?')}, "
            f"agreement {pct(roll.get('class_agreement'))}, full pass {pct(roll.get('pass_rate'))}, safety {pct(roll.get('safety_pass_rate'))}."
        )
    routed_text = ", ".join(f"{k} {v}" for k, v in routed.most_common()) if routed else "none"
    lines.append(
        f"Telegram bot Stage 1 shadow: {'enabled' if stage_enabled else 'not enabled'} on {default_model}; "
        f"{shadow_count} shadow decision(s) since the last summary, {executed_true} executed, guard fired {guard_fired}, guard changed {guard_changed}; "
        f"routing: {routed_text}.{grading} Shadow only; promotion still needs Adam."
    )

    usage = read_json(STATE / "model-usage.json", gaps, "model usage state")
    burn_mode = read_json(STATE / "xai-burn-mode.json", gaps, "xAI burn mode state")
    xai = usage.get("xai") if isinstance(usage, dict) and isinstance(usage.get("xai"), dict) else {}
    service_state = "unknown"
    try:
        out = subprocess.run(
            ["systemctl", "--user", "show", "cios-xai-burn.service", "-p", "ActiveState", "-p", "SubState", "-p", "NRestarts", "--no-pager"],
            check=False, capture_output=True, text=True, timeout=10,
        )
        props = dict(line.split("=", 1) for line in out.stdout.splitlines() if "=" in line)
        if props:
            service_state = f"{props.get('ActiveState', '?')}/{props.get('SubState', '?')}, restarts {props.get('NRestarts', '?')}"
    except Exception as e:
        gaps.append(f"xAI burn service state: unreadable ({type(e).__name__})")
    backoff = ""
    try:
        if float(xai.get("backoff_until") or 0) > time.time():
            backoff = f"; backoff until {fmt_dt(float(xai.get('backoff_until')))}"
    except Exception:
        pass
    all_tiers = burn_mode.get("all_tiers") if isinstance(burn_mode, dict) else "unknown"
    lines.append(
        f"xAI burn: service {service_state}; {xai.get('count', '?')} calls on {xai.get('day', 'today')}; "
        f"benched: {'yes' if xai.get('benched') else 'no'}; all-tier burn mode: {'on' if all_tiers else 'off/unknown'}{backoff}."
    )
    return lines, facts


def gather_blockers(queue: dict, collab_blockers: list[str], gaps: list[str]):
    lines: list[str] = []
    counts = queue.get("counts") or {}
    ready_counts = queue.get("ready_counts") or {}

    needs_review_n = int(counts.get("needs-review") or 0)
    if needs_review_n:
        lines.append(f"Needs-review holds: {needs_review_n} job(s) remain held. Examples: " + "; ".join(queue.get("needs_review", [])[:6]) + ".")
    failed_n = int(counts.get("failed") or 0)
    if failed_n or queue.get("failed_distinct"):
        examples = "; ".join(queue.get("failed", [])[:6])
        lines.append(
            f"Failed jobs: {failed_n} currently failed; {queue.get('failed_distinct', 0)} distinct job(s) hit failed state since the last summary."
            + (f" Current examples: {examples}." if examples else "")
        )
    blocked_n = sum(int(v) for k, v in counts.items() if str(k).startswith("blocked"))
    if blocked_n:
        lines.append(f"Bigger-model blocks: {blocked_n} job(s). Examples: " + "; ".join(queue.get("blocked", [])[:6]) + ".")
    review_n = int(counts.get("review") or 0)
    if review_n:
        lines.append(f"In review: {review_n} job(s). Examples: " + "; ".join(queue.get("review", [])[:6]) + ".")

    ready_rows = int(ready_counts.get("ready") or 0)
    if ready_rows >= 800:
        lines.append(f"PR-ready backlog is at the planner throttle edge: {ready_rows} ready row(s) waiting for PR opening (planner throttles above 800).")
    elif ready_rows:
        lines.append(f"PR-ready backlog: {ready_rows} ready row(s) waiting for PR opening.")

    pacer = read_json(STATE / "pr-pacer.json", gaps, "PR pacer state")
    if isinstance(pacer, dict):
        headroom = pacer.get("headroom") if isinstance(pacer.get("headroom"), list) else []
        latest = headroom[-1] if headroom and isinstance(headroom[-1], dict) else {}
        stalls = pacer.get("stalls") if isinstance(pacer.get("stalls"), list) else []
        last_wave = pacer.get("last_wave") if isinstance(pacer.get("last_wave"), dict) else {}
        note = sanitize(last_wave.get("note"), 120)
        if note == "cap reached":
            lines.append(
                f"PR opening is paused by the local daily cap, not by GitHub quota: GitHub headroom {latest.get('remaining', '?')}, "
                f"recorded stalls {len(stalls)}, queue throttle/403 events since last summary {queue.get('throttle_events', 0)}."
            )
        elif latest or stalls or queue.get("throttle_events"):
            lines.append(
                f"PR pacing: GitHub headroom {latest.get('remaining', '?')}, recorded stalls {len(stalls)}, "
                f"queue throttle/403 events since last summary {queue.get('throttle_events', 0)}."
            )

    flow = read_json(STATE / "queue-flow-watch.json", gaps, "queue flow watch")
    if isinstance(flow, dict):
        warnings = [sanitize(w, 160) for w in (flow.get("warnings") or []) if sanitize(w, 160)]
        if flow.get("alert"):
            lines.append(f"Queue flow watch alert: {sanitize(flow.get('alert_reason'), 200) or 'alert raised'} (as of {flow.get('ts', 'unknown')}).")
        elif warnings:
            lines.append("Queue flow watch: " + "; ".join(warnings[:3]) + f" (as of {flow.get('ts', 'unknown')}).")

    health = read_json(STATE / "health.json", gaps, "health state")
    if isinstance(health, dict):
        incidents = health.get("incidents") if isinstance(health.get("incidents"), list) else []
        for inc in incidents[:3]:
            if isinstance(inc, dict):
                lines.append(f"Health watch: {sanitize(inc.get('detail'), 220)} ({sanitize(inc.get('when'), 80)}).")
        if health.get("ok") is False and not incidents:
            lines.append(f"Health watch reports not-ok as of {health.get('when', 'unknown')}; no incident detail was stored.")

    try:
        usage = shutil.disk_usage("/")
        free_gb = usage.free / (1024 ** 3)
        used_pct = usage.used / usage.total * 100 if usage.total else 0
        disk_line = f"Disk: {free_gb:.1f} GB free, {used_pct:.0f}% used."
        if free_gb < 16 or used_pct >= 70:
            disk_line += " This is below the 16 GB restore-test comfort line and above the 70% worker disk guard."
        lines.append(disk_line)
    except Exception as e:
        gaps.append(f"disk usage: unreadable ({type(e).__name__})")

    guard_text = read_text(STATE / "disk-guard.jsonl", gaps, "disk guard log")
    if guard_text:
        last = None
        for ln in guard_text.splitlines():
            try:
                last = json.loads(ln)
            except Exception:
                continue
        if isinstance(last, dict) and last.get("verdict") == "blocked":
            try:
                free_gb = float(last.get("free_kb") or 0) / (1024 * 1024)
                need_gb = float(last.get("needed_kb") or 0) / (1024 * 1024)
                lines.append(f"Restore disk guard last blocked a test: {free_gb:.1f} GB free vs {need_gb:.1f} GB needed ({last.get('ts', 'time unknown')}).")
            except Exception:
                lines.append("Restore disk guard last verdict was blocked; details were not readable.")

    lines.extend(collab_blockers)
    if not lines:
        lines.append("No blockers found in the sources read for this summary.")
    return lines


def build_summary(since_epoch: float, seed_label: str, state: dict, output_name: str, gaps: list[str]):
    generated = now_et()
    today = generated.strftime("%Y-%m-%d")
    collab_decisions, collab_blockers, collab_meta = gather_collab(since_epoch, state, output_name, gaps)
    queue = gather_queue(since_epoch, gaps)
    bot_lines, bot_facts = gather_bots(since_epoch, gaps)
    blocker_lines = gather_blockers(queue, collab_blockers, gaps)

    decisions = list(collab_decisions)
    for ev in queue.get("notable_events", []):
        decisions.append(f"Queue event: {ev}")
    if not decisions:
        decisions = ["No new decision notes or notable queue decision events were found since the last summary."]

    counts = queue.get("counts") or {}
    ready_counts = queue.get("ready_counts") or {}
    total_jobs = sum(int(v) for v in counts.values()) if counts else 0
    queue_lines = [
        f"Queue totals: {total_jobs} jobs — done {counts.get('done', 0)}, ready-for-PR {counts.get('ready-for-pr', 0)}, "
        f"pending {counts.get('pending', 0)}, running {counts.get('running', 0)}, review {counts.get('review', 0)}, "
        f"needs-review {counts.get('needs-review', 0)}, failed {counts.get('failed', 0)}, blocked {sum(int(v) for k, v in counts.items() if str(k).startswith('blocked'))}, split {counts.get('split', 0)}.",
        f"PR-ready rows: ready {ready_counts.get('ready', 0)}, PR opened {ready_counts.get('pr-opened', 0)}, merged {ready_counts.get('merged', 0)}, "
        f"needs-review {ready_counts.get('needs-review', 0)}, superseded {ready_counts.get('superseded', 0)}.",
        f"Since the last summary: {queue.get('landed_distinct', 0)} distinct job(s) landed ({queue.get('done_distinct', 0)} done/merged, "
        f"{queue.get('ready_distinct', 0)} ready-for-PR), {queue.get('created_distinct', 0)} created, {queue.get('failed_distinct', 0)} hit failed state.",
    ]
    if queue.get("landed"):
        queue_lines.append("Recent landed work: " + "; ".join(queue["landed"][:10]) + ".")
    else:
        queue_lines.append("Recent landed work: none recorded since the last summary.")
    queue_lines.append(f"Board notes read for this window: {collab_meta.get('new_notes', 0)} new note(s), including {collab_meta.get('forex_lock_notes', 0)} automated forex lock note(s).")

    headline_bits = []
    if counts:
        headline_bits.append(f"{counts.get('done', 0)} done, {counts.get('ready-for-pr', 0)} ready-for-PR jobs")
    headline_bits.append(f"{queue.get('landed_distinct', 0)} landed since last summary")
    if bot_facts.get("forex_equity") is not None:
        headline_bits.append(f"forex paper {money(bot_facts.get('forex_equity'))}")
    if bot_facts.get("kraken_equity") is not None:
        headline_bits.append(f"Kraken paper {money(bot_facts.get('kraken_equity'))}")
    headline_bits.append(f"{counts.get('needs-review', 0)} needs-review, {counts.get('failed', 0)} failed")

    lines: list[str] = []
    lines.append(f"# CIOS board summary — {today}")
    lines.append("")
    lines.append(
        f"Written {generated.strftime('%Y-%m-%d %H:%M ET')}. Covers new material since {fmt_dt(since_epoch)} "
        f"({seed_label}). Urgent items stay on Telegram; this is the once-a-day board read."
    )
    lines.append("")
    lines.append("## Headline")
    lines.append("- " + "; ".join(headline_bits) + ".")
    lines.append("")
    lines.append("## Decisions and board notes")
    for item in decisions[:12]:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Queue progress")
    for item in queue_lines:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Paper bots and agents")
    for item in bot_lines:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Blockers and watch items")
    for item in blocker_lines[:16]:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Source gaps")
    if gaps:
        for gap in gaps:
            lines.append(f"- {sanitize(gap, 220)}")
    else:
        lines.append("- None. All planned sources were read for this summary.")
    lines.append("")
    lines.append("## Next read")
    lines.append("- Tomorrow before 08:00 ET. The next summary will cover only material after this one.")
    lines.append("")
    return "\n".join(lines), queue


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the daily CIOS board summary")
    parser.add_argument("--dry-run", action="store_true", help="print summary, write nothing")
    parser.add_argument("--force", action="store_true", help="rewrite today's summary even if it exists")
    parser.add_argument("--since-epoch", type=float, default=None, help="override coverage start epoch (testing)")
    args = parser.parse_args(argv)

    generated = now_et()
    today = generated.strftime("%Y-%m-%d")
    output_name = f"board-summary-{today}.md"
    out_path = COLLAB / output_name
    if out_path.exists() and not args.force and not args.dry_run:
        print(f"board-summary: already posted {output_name}; leaving it unchanged")
        return 0

    gaps: list[str] = []
    state = load_previous_state(gaps)
    now_epoch = time.time()
    if args.since_epoch is not None:
        since_epoch = float(args.since_epoch)
        seed_label = "manual since override"
    else:
        since_epoch, seed_label = seed_since(state, now_epoch, gaps)

    summary, queue = build_summary(since_epoch, seed_label, state, output_name, gaps)
    digest = sha256_bytes(summary.encode("utf-8"))
    if args.dry_run:
        print(summary)
        print(f"\n[dry-run] would write {output_name} sha256={digest[:16]} gaps={len(gaps)}")
        return 0

    atomic_write(out_path, summary)
    new_state = {
        "last_run_epoch": now_epoch,
        "last_run_et": generated.strftime("%Y-%m-%d %H:%M:%S ET"),
        "last_summary_date": today,
        "last_summary_file": output_name,
        "last_summary_sha256": digest,
        "since_epoch_used": since_epoch,
        "since_et": fmt_dt(since_epoch),
        "seed": seed_label,
        "last_event_id": int(queue.get("max_event_id") or 0),
        "collab_hashes": collab_hashes(output_name),
        "gaps": gaps,
    }
    atomic_write(STATE_FILE, json.dumps(new_state, indent=2, sort_keys=True) + "\n")
    print(f"board-summary: wrote {output_name} ({len(summary.encode('utf-8'))} bytes, sha256={digest[:16]}, gaps={len(gaps)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
