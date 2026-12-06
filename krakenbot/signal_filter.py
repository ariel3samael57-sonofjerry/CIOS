"""
Utility functions for filtering signals based on time of day.
"""

import datetime

def filter_by_hour(dt: datetime.datetime) -> bool:
    """
    Return False if the given datetime falls within the high‑false‑positive window
    of 12:00 to 19:59 Eastern Time. Otherwise return True.
    """
    # Convert to Eastern Time (UTC-5 or UTC-4 depending on DST). For simplicity,
    # assume UTC-5 (standard time). Adjust as needed for DST handling.
    eastern_offset = datetime.timedelta(hours=-5)
    eastern_dt = dt + eastern_offset
    hour = eastern_dt.hour
    return not (12 <= hour < 20)


# Job #2008 [KRAKEN SD], PAPER ONLY: drop low-precision signal flags.
# Evidence from paper signal_outcomes: win_rate macd 0.25, rvol 0.25,
# ema_cross 0.26; total pnl -372 / -280 / -336.
LOW_PRECISION_FLAGS = frozenset({"macd", "rvol", "ema_cross"})


def filter_signals(signals, drop=LOW_PRECISION_FLAGS):
    """Return the signals whose ``flag`` is not a low-precision flag.

    ``signals`` is an iterable of mappings with an optional ``"flag"`` key.
    Flags are compared case-insensitively; signals without a flag are kept.
    The input is not modified.
    """
    dropset = {d.lower() for d in drop}
    kept = []
    for s in signals:
        flag = s.get("flag")
        if isinstance(flag, str) and flag.lower() in dropset:
            continue
        kept.append(s)
    return kept
