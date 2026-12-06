"""Maximum drawdown duration for paper krakenbot reports (paper only).

Drawdown duration is how long equity stays below its previous high-water
mark: from the peak bar until equity first gets back to (>=) that peak.
A drawdown still open at the end of the series counts up to the last bar
and is flagged ``ongoing``. Pure function on an equity series; never reads
keys, places orders or touches the live/paper switch.
"""

from __future__ import annotations

import math
from collections.abc import Sequence


def max_drawdown_duration(equity: Sequence[float], ts: Sequence[float] | None = None) -> dict:
    """Longest underwater stretch of ``equity``.

    Returns a dict with:
      bars      - length in bars (recovery_idx - peak_idx, or last - peak if ongoing)
      seconds   - same span in seconds when ``ts`` is given, else None
      peak_idx, trough_idx, recovery_idx (None while ongoing)
      depth     - deepest fractional drawdown inside that stretch (0.12 = 12%)
      ongoing   - True when the longest stretch has not recovered yet
    Non-finite or non-positive equity values are rejected with ValueError.
    Ties keep the earliest stretch.
    """
    n = len(equity)
    if ts is not None and len(ts) != n:
        raise ValueError("ts and equity lengths differ")
    for v in equity:
        if not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            raise ValueError("equity values must be finite and positive")
    best = {"bars": 0, "seconds": 0.0 if ts is not None else None, "peak_idx": None,
            "trough_idx": None, "recovery_idx": None, "depth": 0.0, "ongoing": False}
    if n < 2:
        return best

    def consider(peak_i, end_i, trough_i, depth, recovered):
        bars = end_i - peak_i
        if bars > best["bars"]:
            best.update(bars=bars, peak_idx=peak_i, trough_idx=trough_i,
                        recovery_idx=end_i if recovered else None,
                        depth=depth, ongoing=not recovered,
                        seconds=(float(ts[end_i]) - float(ts[peak_i])) if ts is not None else None)

    peak_i, peak = 0, float(equity[0])
    trough_i, depth = 0, 0.0
    under = False
    for i in range(1, n):
        e = float(equity[i])
        if e >= peak:
            if under:
                consider(peak_i, i, trough_i, depth, True)
                under = False
            peak_i, peak, depth = i, e, 0.0
        else:
            dd = (peak - e) / peak
            if not under or dd > depth:
                trough_i, depth = i, dd
            under = True
    if under:
        consider(peak_i, n - 1, trough_i, depth, False)
    return best


def format_duration(seconds: float | None, bars: int) -> str:
    """Human-readable span: '3d 4h' / '5h 10m' / '12 bars'."""
    if seconds is None:
        return f"{bars} bars"
    s = int(seconds)
    d, rem = divmod(s, 86400)
    h, rem = divmod(rem, 3600)
    m = rem // 60
    if d:
        return f"{d}d {h}h"
    if h:
        return f"{h}h {m}m"
    return f"{m}m"


def equity_series(state: dict, journal: list) -> tuple[list, list]:
    """Pull (ts, equity) points from state['equity_history'] ([ts, eq] pairs
    or {"ts", "equity"} dicts) or journal entries of type 'equity'.
    Unparseable points are skipped; output is sorted by ts."""
    pts = []
    for p in (state or {}).get("equity_history") or []:
        try:
            t, e = (p["ts"], p["equity"]) if isinstance(p, dict) else (p[0], p[1])
            pts.append((float(t), float(e)))
        except (KeyError, IndexError, TypeError, ValueError):
            continue
    if not pts:
        for j in journal or []:
            if isinstance(j, dict) and j.get("type") == "equity":
                try:
                    pts.append((float(j["ts"]), float(j["equity"])))
                except (KeyError, TypeError, ValueError):
                    continue
    pts = [p for p in pts if math.isfinite(p[0]) and math.isfinite(p[1]) and p[1] > 0]
    pts.sort(key=lambda p: p[0])
    return [p[0] for p in pts], [p[1] for p in pts]
