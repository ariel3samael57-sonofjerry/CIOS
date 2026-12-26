#!/usr/bin/env python3
"""External health check for cios-system-manager (independent of the service).
Verifies service active + ledger advancing; auto-restarts on silence;
crash-loop detection with one consolidated alert. Runs via its own timer."""
import json, subprocess, time
from pathlib import Path

BASE = Path("/root/cios/state/system-manager")
LEDGER = BASE / "ledger.jsonl"
ALERT = BASE / "health-alert.json"
STATE = BASE / "health-state.json"
MAX_LEDGER_AGE_SEC = 2400  # cycle 900s + slack


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return r.returncode, (r.stdout + r.stderr).strip()


def load(p, d):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return d


def main():
    now = int(time.time())
    prev = load(STATE, {"restarts_seen": 0, "restart_events": []})
    _, active = sh(["systemctl", "is-active", "cios-system-manager.service"])
    _, out = sh(["systemctl", "show", "cios-system-manager.service",
                 "-p", "NRestarts", "-p", "MainPID"])
    props = dict(l.split("=", 1) for l in out.splitlines() if "=" in l)
    nrestarts = int(props.get("NRestarts", 0) or 0)
    ledger_age = now - int(LEDGER.stat().st_mtime) if LEDGER.exists() else None
    problems, actions = [], []
    if active != "active":
        problems.append(f"service not active: {active}")
    if ledger_age is None or ledger_age > MAX_LEDGER_AGE_SEC:
        problems.append(f"ledger silent: age={ledger_age}s")
    # crash-loop: >3 restarts in trailing hour
    events = [t for t in prev.get("restart_events", []) if now - t < 3600]
    delta = max(0, nrestarts - prev.get("restarts_seen", 0))
    events += [now] * delta
    crash_loop = len(events) > 3
    if crash_loop:
        problems.append(f"crash-loop: {len(events)} restarts in 1h")
    if problems and not crash_loop:
        rc, o = sh(["systemctl", "restart", "cios-system-manager.service"])
        actions.append({"action": "restart-service", "rc": rc, "out": o[:160]})
        _, active_after = sh(["systemctl", "is-active", "cios-system-manager.service"])
        actions.append({"action": "verify", "active": active_after})
    alert = {"updated_at": now, "healthy": not problems, "active": active,
             "main_pid": props.get("MainPID"), "nrestarts": nrestarts,
             "ledger_age_sec": ledger_age, "problems": problems,
             "actions": actions, "crash_loop": crash_loop,
             "note": "one consolidated record; repeats update, never spam"}
    BASE.mkdir(parents=True, exist_ok=True)
    ALERT.write_text(json.dumps(alert, indent=1))
    STATE.write_text(json.dumps({"restarts_seen": nrestarts,
                                 "restart_events": events,
                                 "last_check": now}, indent=1))
    print(json.dumps(alert))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
