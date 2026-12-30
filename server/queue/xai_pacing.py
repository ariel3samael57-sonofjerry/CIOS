#!/usr/bin/env python3
"""xAI free-quota pacing guard (accepted Idea 2026-12-30).

Burn mode puts xAI first for every job; on 2026-12-29 that exhausted the
free quota after 195 successes at ~05:39 UTC, ~18h before the next reset.
This guard tracks successes in the current UTC reset window, projects
exhaustion at the measured pace, and when exhaustion projects before the
next reset it reserves xAI for top-priority work (priority=1 or
morder<=-15, which covers forex) and pre-routes lower-priority jobs to
the remaining chain (OpenRouter/Groq/local/...). Priorities are never
changed, no top-up is ever attempted, and every reroute decision is
logged with its reason. Disable by setting {"enabled": false} in
/root/cios/state/xai-pacing.json (reversible, no code change).
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

STATE = Path("/root/cios/state/xai-pacing.json")
LOG = Path("/root/cios/state/xai-pacing-log.jsonl")
USAGE = Path("/root/cios/state/model-usage.json")
DEFAULTS = {
    "enabled": True,
    # Learned capacity: successes before HTTP 402 in prior windows.
    # Dec 29 2026 burn = 195. Tightens/loosens as windows are recorded.
    "history": [{"date": "2026-12-29", "successes_before_402": 195}],
    "capacity_estimate": 195,
    "min_sample": 20,          # successes before pace projection is trusted
    "reserve_fraction": 0.5,   # also reserve once half the estimate is spent
    "top_morder": -15,         # morder <= this (forex/security) is top tier
}


def _state() -> dict:
    d = dict(DEFAULTS)
    try:
        d.update(json.loads(STATE.read_text()) or {})
    except Exception:
        pass
    return d


def _successes_today(now: float) -> int:
    try:
        rec = (json.loads(USAGE.read_text()) or {}).get("xai") or {}
        today = datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%d")
        if rec.get("day") == today:
            return int(rec.get("count") or 0)
    except Exception:
        pass
    return 0


def decision(job=None, now: float | None = None, successes: int | None = None) -> dict:
    """Return pacing decision for a job (or the window, if job is None)."""
    now = time.time() if now is None else now
    st = _state()
    dt = datetime.fromtimestamp(now, timezone.utc)
    elapsed_h = dt.hour + dt.minute / 60 + dt.second / 3600
    hours_left = max(0.0, 24.0 - elapsed_h)
    succ = _successes_today(now) if successes is None else int(successes)
    capacity = max(1, int(st.get("capacity_estimate") or 195))
    pace = succ / elapsed_h if elapsed_h > 0.05 else 0.0
    sustainable = capacity / 24.0
    projected_hours_to_exhaust = (capacity - succ) / pace if pace > 0 else float("inf")
    projecting_early = (
        succ >= int(st.get("min_sample") or 20)
        and pace > sustainable
        and projected_hours_to_exhaust < hours_left
    )
    reserve = bool(st.get("enabled", True)) and (
        projecting_early or succ >= capacity * float(st.get("reserve_fraction") or 0.5)
    )
    top = False
    if job is not None:
        try:
            top = int(job["priority"] or 0) == 1 or int(job["morder"] or 0) <= int(st.get("top_morder", -15))
        except Exception:
            top = False
    allow_xai = (not reserve) or top
    return {
        "ts": dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "enabled": bool(st.get("enabled", True)),
        "successes": succ,
        "capacity_estimate": capacity,
        "pace_per_hour": round(pace, 2),
        "sustainable_per_hour": round(sustainable, 2),
        "hours_left_in_window": round(hours_left, 2),
        "projected_hours_to_exhaust": (round(projected_hours_to_exhaust, 2)
                                       if projected_hours_to_exhaust != float("inf") else None),
        "reserve_for_top_priority": reserve,
        "job_id": (job["id"] if job is not None else None),
        "job_top_priority": top,
        "allow_xai": allow_xai,
        "reroute_lower_to": "openrouter/groq/local chain (xai removed)",
        "reason": ("pace projects exhaustion before reset; xAI reserved for "
                   "priority=1/morder<=-15" if reserve and not top else
                   "top-priority job keeps xAI" if reserve else
                   "pace sustainable within reset window"),
    }


def allow_xai_for(job, now: float | None = None, successes: int | None = None) -> bool:
    d = decision(job, now=now, successes=successes)
    if d["reserve_for_top_priority"]:
        try:
            with LOG.open("a") as f:
                f.write(json.dumps(d) + "\n")
        except Exception:
            pass
    return bool(d["allow_xai"])


def replay_dec29() -> dict:
    """Replay the Dec 29 burn: 195 successes, 402 at 05:39 UTC.

    Pace from the burn log: count=167 at 05:00 UTC, 195 at exhaustion.
    Model successes as linear at the measured ~33/hr and find the first
    success at which lower-priority work would have been rerouted.
    """
    base = datetime(2026, 12, 29, tzinfo=timezone.utc).timestamp()
    pace = 195 / 5.65  # successes/hour to 05:39 UTC exhaustion
    lower = {"id": 0, "priority": 0, "morder": 0}
    for succ in range(0, 196):
        now = base + (succ / pace) * 3600
        d = decision(lower, now=now, successes=succ)
        if d["reserve_for_top_priority"]:
            return {"first_reroute_at_success": succ,
                    "at_utc": datetime.fromtimestamp(now, timezone.utc).strftime("%H:%M"),
                    "exhaustion_success": 195, "exhaustion_utc": "05:39",
                    "decision": d}
    return {"first_reroute_at_success": None}


if __name__ == "__main__":
    print(json.dumps({"current": decision(), "replay_dec29": replay_dec29()}, indent=1))
