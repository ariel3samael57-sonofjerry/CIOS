"""
Paper exit policy for the krakenbot copy in the CIOS repo. PAPER ONLY.

Job #909 (self-dev): 'stop_too_tight_noise' was the #1 loss cause (134
cases), and 225 of 291 exits were trailing stops, many of them triggered by
normal volatility ('low_liquidity_vol_spike', 52). The trailing distance is
widened by 50%:

    trail: 0.004 -> 0.006   (0.4 % -> 0.6 % from the peak)
    trail_atr_mult: 1.0 -> 1.5  (ATR-based variant)

The trail arms only once net gain reaches min_net_profit + arm_buffer, so a
wider trail never turns a would-be winner into a loss past the catastrophic
stop. Pure functions, no I/O, no orders.
"""

import math

PREVIOUS_TRAIL = 0.004
PREVIOUS_TRAIL_ATR_MULT = 1.0
WIDEN_FACTOR = 1.5

DEFAULTS = {
    "catastrophic_stop": 0.03,   # hard stop below entry, always active
    "min_net_profit": 0.004,     # net gain floor for a trail exit
    "arm_buffer": 0.002,         # trail arms once gain >= min_net + buffer
    "trail": round(PREVIOUS_TRAIL * WIDEN_FACTOR, 6),
    "trail_atr_mult": round(PREVIOUS_TRAIL_ATR_MULT * WIDEN_FACTOR, 6),
    "fee_rt": 0.0,               # round-trip fees as a fraction (paper)
}


def trail_distance(params: dict, atr_pct: float | None = None) -> float:
    """Trail distance as a fraction of the peak: the wider of the fixed
    trail and trail_atr_mult * ATR% (when ATR% is known)."""
    d = params["trail"]
    if atr_pct is not None and not math.isnan(atr_pct) and atr_pct > 0:
        d = max(d, params["trail_atr_mult"] * atr_pct)
    return d


def net_gain(entry: float, px: float, params: dict) -> float:
    return (px - entry) / entry - params.get("fee_rt", 0.0)


def exit_reason(entry: float, peak: float, px: float, params: dict = DEFAULTS,
                atr_pct: float | None = None) -> str | None:
    """
    Decide a long position's exit at price px.

    Returns "catastrophic_stop", "trail_profit" or None (hold).
    """
    if entry <= 0 or px <= 0:
        raise ValueError("prices must be positive")
    peak = max(peak, px, entry)
    if px <= entry * (1 - params["catastrophic_stop"]):
        return "catastrophic_stop"
    armed = net_gain(entry, peak, params) >= params["min_net_profit"] + params["arm_buffer"]
    if not armed:
        return None
    if px <= peak * (1 - trail_distance(params, atr_pct)) and \
            net_gain(entry, px, params) >= params["min_net_profit"]:
        return "trail_profit"
    return None


def simulate(prices, params: dict = DEFAULTS, atr_pct: float | None = None):
    """Run one long position from prices[0]; return (exit_index, reason)
    or (None, None) if it is still open at the end."""
    entry = prices[0]
    peak = entry
    for i, px in enumerate(prices[1:], start=1):
        peak = max(peak, px)
        r = exit_reason(entry, peak, px, params, atr_pct)
        if r:
            return i, r
    return None, None
