#!/usr/bin/env python3
"""
LP Watchdog: hourly checks for MYST pool health.
Alerts via tg-notify on state transitions only.
Paper-only: no keys, no transactions.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

STATE_DIR = Path("/root/cios/state/uniswap-lp")
OUT_DIR = Path("/root/cios/out")
TG_NOTIFY = "/usr/local/bin/tg-notify"

TVL_THRESHOLD = 50_000  # USD
APR_COLLAPSE_PCT = 0.50  # 50% vs 7d median
STALE_HOURS = 3

CHECKS = [
    "tvl_below_threshold",
    "apr_collapse",
    "il_exceeds_fees",
    "scanner_stale",
    "trial_stale",
    "timer_inactive",
]


def load_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        with path.open() as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def save_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as f:
        json.dump(data, f, separators=(",", ":"))
    tmp.replace(path)


def send_alert(message: str) -> bool:
    """Send alert via tg-notify. Returns True on success."""
    try:
        subprocess.run([TG_NOTIFY, message], check=True, timeout=10)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return False


def check_tvl(state: Dict[str, Any]) -> Optional[str]:
    tvl = state.get("tvl_usd")
    if tvl is not None and tvl < TVL_THRESHOLD:
        return f"MYST pool TVL ${tvl:,.0f} < ${TVL_THRESHOLD:,}"
    return None


def check_apr(state: Dict[str, Any]) -> Optional[str]:
    apr = state.get("fee_apr_7d_median")
    current = state.get("fee_apr_current")
    if apr is not None and current is not None and apr > 0:
        if current / apr < (1 - APR_COLLAPSE_PCT):
            return f"Fee APR collapsed: {current:.2%} vs 7d median {apr:.2%} (>50% drop)"
    return None


def check_il(state: Dict[str, Any]) -> Optional[str]:
    sleeves = state.get("sleeves", {})
    for name, data in sleeves.items():
        cum_il = data.get("cumulative_il_usd", 0)
        cum_fees = data.get("cumulative_fees_usd", 0)
        if cum_il > cum_fees:
            return f"Sleeve {name}: cumulative IL ${cum_il:,.0f} > fees ${cum_fees:,.0f}"
    return None


def check_stale(state: Dict[str, Any], key: str, label: str) -> Optional[str]:
    ts = state.get(key)
    if ts is None:
        return f"{label}: no timestamp"
    age_h = (time.time() - ts) / 3600
    if age_h > STALE_HOURS:
        return f"{label} stale {age_h:.1f}h (last {ts})"
    return None


def check_timer() -> Optional[str]:
    """Check if systemd timer is active."""
    try:
        result = subprocess.run(
            ["systemctl", "is-active", "cios-uniswap-lp-scanner.timer"],
            capture_output=True, text=True, timeout=5
        )
        if result.stdout.strip() != "active":
            return "Scanner timer inactive"
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return "Cannot check timer status"
    return None


def run_checks() -> Dict[str, Optional[str]]:
    """Run all checks. Returns dict of check_name -> alert_message (or None)."""
    pool_state = load_json(STATE_DIR / "pool.json") or {}
    scanner_state = load_json(STATE_DIR / "scanner.json") or {}
    trial_state = load_json(STATE_DIR / "trial.json") or {}

    results = {}
    results["tvl_below_threshold"] = check_tvl(pool_state)
    results["apr_collapse"] = check_apr(pool_state)
    results["il_exceeds_fees"] = check_il(pool_state)
    results["scanner_stale"] = check_stale(scanner_state, "last_tick", "Scanner")
    results["trial_stale"] = check_stale(trial_state, "last_tick", "Trial")
    results["timer_inactive"] = check_timer()
    return results


def load_alert_state() -> Dict[str, bool]:
    path = STATE_DIR / "watchdog_alerts.json"
    data = load_json(path)
    if data is None:
        return {k: False for k in CHECKS}
    return {k: data.get(k, False) for k in CHECKS}


def save_alert_state(state: Dict[str, bool]) -> None:
    save_json(STATE_DIR / "watchdog_alerts.json", state)


def write_report(check_results: Dict[str, Optional[str]], alert_state: Dict[str, bool]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d-%H%M%S")
    path = OUT_DIR / f"uniswap-lp-watchdog-{ts}.md"
    lines = [
        f"# LP Watchdog Report {ts}",
        "",
        "| Check | Status | Alerted |",
        "|-------|--------|---------|",
    ]
    for check in CHECKS:
        msg = check_results.get(check)
        alerted = alert_state.get(check, False)
        status = msg or "OK"
        lines.append(f"| {check} | {status} | {'yes' if alerted else 'no'} |")
    path.write_text("\n".join(lines) + "\n")


def main() -> int:
    check_results = run_checks()
    alert_state = load_alert_state()
    new_alert_state = alert_state.copy()
    any_alert = False

    for check, msg in check_results.items():
        was_alerted = alert_state.get(check, False)
        now_alerted = msg is not None

        if now_alerted and not was_alerted:
            # Transition to alert: send notification
            full_msg = f"[LP Watchdog] {msg}"
            if send_alert(full_msg):
                new_alert_state[check] = True
                any_alert = True
            else:
                print(f"Failed to send alert: {full_msg}", file=sys.stderr)
        elif not now_alerted and was_alerted:
            # Transition to clear: send recovery notice
            full_msg = f"[LP Watchdog] RECOVERED: {check}"
            if send_alert(full_msg):
                new_alert_state[check] = False
                any_alert = True
            else:
                print(f"Failed to send recovery: {full_msg}", file=sys.stderr)

    if any_alert or check_results != {k: None for k in CHECKS}:
        save_alert_state(new_alert_state)

    write_report(check_results, new_alert_state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
