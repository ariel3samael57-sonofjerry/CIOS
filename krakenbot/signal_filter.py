"""
Signal gates for the paper krakenbot (CIOS repo copy). PAPER ONLY.

- filter_by_hour(dt): original time-of-day gate (12:00-19:59 ET blocked).
- should_emit(dt, atr_pct): job #2536 gate applied right before a signal is
  emitted. It skips the signal when the Eastern-time hour is in [12, 20) or
  when ATR% is below 0.003. These thresholds come from the self-dev
  worst_conditions rows (false-positive rate > 0.83, net < -0.8):
  midday/afternoon ET entries and very quiet (low-ATR) tape.

Eastern time is DST-aware via zoneinfo; naive datetimes are treated as UTC.
"""

import datetime
import math
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")

# Job #2536 gate parameters.
BLOCKED_HOURS_ET = (12, 20)   # [start, end) in Eastern time (12-15, 16-19)
MIN_ATR_PCT = 0.003           # skip entries when ATR / price < 0.3 %

# Skip reasons returned by gate_reason().
REASON_HOUR = "et_hour_blocked"
REASON_LOW_ATR = "low_atr"


def to_eastern(dt: datetime.datetime) -> datetime.datetime:
    """Convert dt to US/Eastern. Naive datetimes are assumed to be UTC."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.UTC)
    return dt.astimezone(ET)


def hour_blocked(dt: datetime.datetime, blocked=BLOCKED_HOURS_ET) -> bool:
    """True when dt's Eastern hour is inside the [start, end) window."""
    start, end = blocked
    return start <= to_eastern(dt).hour < end


def filter_by_hour(dt: datetime.datetime) -> bool:
    """
    Return False if dt falls within the high-false-positive window of
    12:00 to 19:59 Eastern Time, otherwise True. (Now DST-aware; it used
    to assume a fixed UTC-5 offset.)
    """
    return not hour_blocked(dt)


def gate_reason(dt: datetime.datetime, atr_pct: float | None,
                blocked=BLOCKED_HOURS_ET, min_atr_pct=MIN_ATR_PCT) -> str | None:
    """
    Return the reason a signal at dt with the given ATR% should be skipped,
    or None if it may be emitted. A missing/NaN ATR% counts as low ATR
    (fail closed: no volatility estimate, no entry).
    """
    if hour_blocked(dt, blocked):
        return REASON_HOUR
    if atr_pct is None or math.isnan(atr_pct) or atr_pct < min_atr_pct:
        return REASON_LOW_ATR
    return None


def should_emit(dt: datetime.datetime, atr_pct: float | None, **kw) -> bool:
    """True when the signal passes the ET-hour and low-ATR gates (job #2536)."""
    if hour_blocked(dt) or atr_pct is None or math.isnan(atr_pct) or atr_pct < 0.003:
        return False
    return gate_reason(dt, atr_pct, **kw) is None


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

    def filter_entry(self, data):
        hour_et = to_eastern(data.get("dt")).hour
        if hour_et in (12, 16) or hour_et in (16, 20): return False
        if hour_blocked(data.get("dt")) or (data.get("atr_pct") or 0) < 0.003:
            return False
        if not self._ema_cross(data):
            return False
        return self.should_enter(data)

    def _ema_cross(self, data):
        return True

class SignalFilter:
    def __init__(self, rvol_gate_enabled: bool = False, rvol_min_precision: float = 0.30):
        self.rvol_gate_enabled = rvol_gate_enabled
        self.rvol_min_precision = rvol_min_precision

        self.w_volume = 1.4

    def should_enter(self, signal: dict) -> bool:
        """
        Determine if a signal should be entered.

        Args:
            signal: Dictionary containing signal components and metadata.

        Returns:
            True if the signal passes the filter, False otherwise.
        """
        atr_pct = signal.get("atr_pct") or 0
        range20 = signal.get("range20") or 0
        if atr_pct < 0.003 or range20 < 0.012:
            return False
        if atr_pct < 0.003 or 12 <= hour_et < 20:
            return False
        if atr_pct < 0.003 or range20 < 0.012:
            return False
        if not self.rvol_gate_enabled:
            return True

    def combine(self, w_volume=1.4, w_momentum=0.6, w_breakout=0.6):
        assert abs(w_volume + w_momentum + w_breakout - 1.0) < 1e-9
        self.w_volume = w_volume
        self.w_momentum = w_momentum
        self.w_breakout = w_breakout
        return True

        hour_et = to_eastern(signal.get("dt")).hour
        if hour_et in range(12, 20): return False

        if atr_pct < 0.003 or range20 < 0.012:
            return False
        components = signal.get("components", [])
        if "volume_confirmation" in components:
            self.w_volume = 1.4

        if not components:
            return True

        # Check if 'flag:rvol' is the only support component
        rvol_only = all(c == "flag:rvol" for c in components)
        if not rvol_only:
            return True

        # If only rvol, check realized precision
        precision = signal.get("realized_precision", 0.0)
        return precision >= self.rvol_min_precision


if __name__ == "__main__":
    # Basic self-test
    sf = SignalFilter(rvol_gate_enabled=True, rvol_min_precision=0.30)

    # Should reject: only rvol, low precision
    assert sf.should_enter({"components": ["flag:rvol"], "realized_precision": 0.25}) is False

    # Should accept: only rvol, high precision
    assert sf.should_enter({"components": ["flag:rvol"], "realized_precision": 0.35}) is True

    # Should accept: multiple components
    assert sf.should_enter({"components": ["flag:rvol", "trend:up"], "realized_precision": 0.10}) is True

    # Should accept: gate disabled
    sf_disabled = SignalFilter(rvol_gate_enabled=False)
    assert sf_disabled.should_enter({"components": ["flag:rvol"], "realized_precision": 0.0}) is True
