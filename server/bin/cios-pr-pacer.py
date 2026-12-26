#!/usr/bin/env python3
"""CIOS PR pacer: paced waves + quota monitor + daily readout.

Consolidates paced_open.py spacing, pr_hold.resume_batch priority order
(morder ASC) + 500/day cap, and merge_green quota discipline into one
standing service with carried state (opened/merged/throttled, headroom
trend, stall cause github-vs-local). Quota read failure is never zero.
"""
import json, sqlite3, sys, time
from pathlib import Path

sys.path.insert(0, "/root/cios/queue")
import pr_hold

STATE = Path("/root/cios/state/pr-pacer.json")
LOG = Path("/root/cios/out/pr-pacer.log")
WAVE_LIMIT = 50          # opens per 30-min wave (paced, secondary-safe)
QUOTA_FLOOR = 800        # matches merge_green sweep floor

def load_state():
    try:
        return json.loads(STATE.read_text())
    except Exception:
        return {"opened": [], "merged": [], "throttled": [],
                "headroom": [], "stalls": [], "last_wave": None}

def save_state(st):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, indent=1))

def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    line = "%s %s" % (time.strftime("%Y-%m-%d %H:%M:%S %Z"), msg)
    print(line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")

def quota(cfg):
    """(remaining|None, cause) — None means read failed, NOT zero."""
    try:
        rc, rl = pr_hold._default_gh(cfg, "GET", "https://api.github.com/rate_limit")
        if rc != 200 or not isinstance(rl, dict) or "rate" not in rl:
            return None, "local/read-failure rc=%s" % rc
        return int((rl.get("rate") or {}).get("remaining") or 0), "github"
    except Exception as e:
        return None, "local/read-failure %s" % type(e).__name__

def counts(c):
    q = lambda s: c.execute("SELECT COUNT(*) FROM ready_for_pr WHERE status=?", (s,)).fetchone()[0]
    return {"ready": q("ready"), "pr_opened": q("pr-opened"), "merged": q("merged"),
            "quarantined": q("quarantined"), "skipped": q("skipped")}

def wave(limit_override=None):
    cfg = pr_hold.load_cfg()
    st = load_state()
    c = pr_hold.db()
    rem, cause = quota(cfg)
    st["headroom"] = (st["headroom"] + [{"ts": int(time.time()), "remaining": rem, "cause": cause}])[-96:]
    opened_today = pr_hold.opened_today(c)
    cap = pr_hold.max_per_day(cfg)
    room = max(0, cap - opened_today)
    before = counts(c)
    if rem is None:
        st["stalls"].append({"ts": int(time.time()), "cause": cause, "kind": "quota-read"})
        log("wave paused: quota read failed [%s]; opened_today=%d/%d backlog=%s" % (cause, opened_today, cap, before))
        save_state(st); return
    if rem < QUOTA_FLOOR:
        st["stalls"].append({"ts": int(time.time()), "cause": "github/quota %d" % rem, "kind": "quota-low"})
        log("wave paused: quota %d < %d [cause=github/quota]; opened_today=%d/%d" % (rem, QUOTA_FLOOR, opened_today, cap))
        save_state(st); return
    if room <= 0:
        log("wave: daily cap reached (%d/%d) [cause=local/cap]; quota=%d backlog=%s" % (opened_today, cap, rem, before))
        st["last_wave"] = {"ts": int(time.time()), "opened": 0, "note": "cap reached"}
        save_state(st); return
    # Secondary-limit backoff: a 403/429 wave sets backoff_until; later
    # waves skip opening (merge sweep still runs) until it expires.
    backoff_until = int(st.get("backoff_until") or 0)
    if backoff_until > int(time.time()):
        log("wave: opening backoff until %d (%ds left); merge sweep only"
            % (backoff_until, backoff_until - int(time.time())))
        mmsg = pr_hold.merge_green(cfg=cfg, c=c)
        st["last_wave"] = {"ts": int(time.time()), "rmsg": "backoff",
                           "mmsg": mmsg[:200], "backlog_after": counts(c)}
        st["last_success_ts"] = int(time.time())
        save_state(st); return
    limit = min(WAVE_LIMIT, room)
    if limit_override:
        limit = min(limit, int(limit_override))
    try:
        # Pacer is the standing drain: wait longer for the resume lock
        # than a worker prelude (bounded batches turn the lock over).
        rmsg = pr_hold.resume_batch(cfg=cfg, c=c, limit=opened_today + limit,
                                    lock_timeout=600)
    except TimeoutError as e:
        # Lock starvation must be a recorded stall, not a FAILED unit
        # repeated every 30m since 2026-12-23 with no state update.
        st["stalls"].append({"ts": int(time.time()), "cause": "local/lock-held",
                             "kind": "lock", "detail": str(e)[:120]})
        st["last_wave"] = {"ts": int(time.time()), "rmsg": "lock-held: %s" % e,
                           "backlog_after": counts(c)}
        log("wave stalled: %s [cause=local/lock-held]; backlog=%s" % (e, counts(c)))
        save_state(st); return
    mmsg = pr_hold.merge_green(cfg=cfg, c=c)
    after = counts(c)
    if "403" in (rmsg + mmsg) or "429" in (rmsg + mmsg) or "throttled" in rmsg:
        st["throttled"].append({"ts": int(time.time()), "rmsg": rmsg[:120], "mmsg": mmsg[:120]})
        st["stalls"].append({"ts": int(time.time()), "cause": "github/throttle", "kind": "throttle"})
        # Exponential backoff 30m -> 4h cap, reset on a clean wave.
        prev = int(st.get("backoff_sec") or 0)
        st["backoff_sec"] = min(4 * 3600, max(1800, prev * 2))
        st["backoff_until"] = int(time.time()) + st["backoff_sec"]
    else:
        st["backoff_sec"] = 0
        st["backoff_until"] = 0
    st["last_wave"] = {"ts": int(time.time()), "rmsg": rmsg[:200], "mmsg": mmsg[:200],
                       "quota_before": rem, "backlog_before": before, "backlog_after": after}
    st["last_success_ts"] = int(time.time())
    log("wave: quota=%d room=%d | %s | %s | backlog %s -> %s" % (rem, room, rmsg[:140], mmsg[:140], before, after))
    save_state(st)

def readout():
    cfg = pr_hold.load_cfg()
    st = load_state()
    c = pr_hold.db()
    rem, cause = quota(cfg)
    opened_today = pr_hold.opened_today(c)
    cap = pr_hold.max_per_day(cfg)
    day_start = pr_hold.now_et().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    merged_today = _merged_today_gh(cfg)
    stalls = [s for s in st["stalls"] if s["ts"] >= day_start]
    lines = [
        "PR throughput readout — %s" % time.strftime("%Y-%m-%d"),
        "Opens today: %d / %d cap" % (opened_today, cap),
        "Merges today: %s (merged total %d)" % (merged_today if merged_today is not None else "n/a", counts(c)["merged"]),
        "Backlog: %s" % counts(c),
        "GitHub headroom: %s [%s]" % (rem if rem is not None else "read failed", cause),
        "Stalls today: %d %s" % (len(stalls), "; ".join(sorted({s["cause"] for s in stalls})) or "none"),
    ]
    out = Path("/root/cios/out/pr-readouts/%s.md" % time.strftime("%Y-%m-%d"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    log("readout: " + " | ".join(lines[1:]))
    print("\n".join(lines))


def _merged_today_gh(cfg):
    try:
        sec = pr_hold._section(cfg)
        day = time.strftime("%Y-%m-%d")
        rc, rl = pr_hold._default_gh(cfg, "GET",
            "https://api.github.com/search/issues?q=repo:%s/%s+is:pr+is:merged+merged:>=%s&per_page=1" % (
                sec.get("owner", ""), sec.get("repo", ""), day))
        return int((rl or {}).get("total_count")) if rc == 200 else None
    except Exception:
        return None

def _has_updated(c):
    cols = [r[1] for r in c.execute("PRAGMA table_info(ready_for_pr)")]
    return "updated_at" in cols

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "wave"
    _limit = None
    if "--limit" in sys.argv:
        _limit = int(sys.argv[sys.argv.index("--limit") + 1])
    if cmd == "readout":
        readout()
    else:
        wave(limit_override=_limit)
