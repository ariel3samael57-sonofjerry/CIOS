"""Forex strategy — the strategy named in state/strategy.json
(strategy_family / strategy_params / strategy_components) on H4, 7 majors.

Default / incumbent: EMA(12)/EMA(26) crossover. Backtest (400 H4 candles,
~66 days, 10k units, 1.5 pips spread): 94 trades, 29.8% win, +1121 pips
net, ~+$899 net USD. Holds up thinly (low win rate, trend-following
profile, 2/7 pairs negative, small sample). H1 same strategy FAILS
(-265 pips) — not used. Paper-trade on the 7 majors only; cross pairs
inconclusive (API maintenance).

signal_ohlc() dispatches the configured family via botlib; signal()
is the legacy EMA-only entry point (kept for the self-dev dry-run
fallback and backward compat).
"""

import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))


def load_config():
    with open(os.path.join(BASE, 'state', 'strategy.json')) as f:
        return json.load(f)


def pip(pair):
    return 0.01 if pair.endswith('_JPY') else 0.0001


def ema(vals, n):
    k = 2.0 / (n + 1)
    out, s = [], None
    for v in vals:
        s = v if s is None else v * k + s * (1 - k)
        out.append(s)
    return out


def signal(closes, fast=12, slow=26):
    """Return +1 (long), -1 (short), or 0 (not enough data)."""
    if len(closes) < slow + 2:
        return 0
    ef = ema(closes, fast)
    es = ema(closes, slow)
    return 1 if ef[-1] > es[-1] else -1


def signal_ohlc(ohlc, cfg):
    """Return +1 (long), -1 (short), or 0 (not enough data) for the
    strategy named in cfg (strategy_family / strategy_params /
    strategy_components). Falls back to the EMA crossover when no
    family is set (backward compat with the old EMA-only config).
    Non-EMA families are built via botlib.make_strategy; the import
    is guarded so the forexbot still runs (EMA only) if botlib is
    unavailable. The signal is the LAST element of the botlib signal
    series (the current bar)."""
    cfg = cfg or {}
    family = cfg.get('strategy_family') or 'ema_cross'
    params = cfg.get('strategy_params') or {}
    fast = params.get('fast', cfg.get('fast_ema', 12))
    slow = params.get('slow', cfg.get('slow_ema', 26))
    closes = ohlc.get('close') or []
    if family == 'ema_cross':
        return signal(closes, fast, slow)
    try:
        _cios = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if _cios not in sys.path:
            sys.path.insert(0, _cios)
        from botlib import strategies as _strats
    except Exception:
        # botlib unavailable: fall back to EMA (the only strategy
        # computable without it).
        return signal(closes, fast, slow)
    try:
        if family == 'composite':
            components = cfg.get('strategy_components') or []
            fns = [(_strats.make_strategy(c['family'], **c['params']),
                    c.get('weight', 1.0)) for c in components]
            fn = _strats.composite_strategy('composite', fns)
        else:
            fn = _strats.make_strategy(family, **params)
        series = fn(ohlc)
    except Exception:
        return 0
    if not series:
        return 0
    last = series[-1]
    return 1 if last > 0 else (-1 if last < 0 else 0)


def usd_pnl(pair, units, entry, exit_, direction):
    """USD P&L for `units` of base currency, direction +1 long / -1 short."""
    if pair.endswith('_USD'):
        return direction * units * (exit_ - entry)
    if pair.startswith('USD_'):
        return direction * units * (exit_ - entry) / exit_
    return None


def pips_pnl(pair, entry, exit_, direction):
    return direction * (exit_ - entry) / pip(pair)


def atr(high, low, close, n=14):
    if len(high) != len(low) or len(low) != len(close):
        return []
    tr = []
    for i in range(len(high)):
        if i == 0:
            tr.append(high[i] - low[i])
        else:
            tr1 = high[i] - low[i]
            tr2 = abs(high[i] - close[i-1])
            tr3 = abs(low[i] - close[i-1])
            tr.append(max(tr1, tr2, tr3))
    atr_vals = []
    for i in range(len(tr)):
        if i < n - 1:
            atr_vals.append(None)
        elif i == n - 1:
            s = sum(tr[:n])
            atr_vals.append(s / n)
        else:
            prev = atr_vals[-1]
            atr_vals.append((prev * (n - 1) + tr[i]) / n)
    return atr_vals


def stop_target(entry, direction, atr_value, stop_mult=1.5, target_mult=3.0):
    if atr_value is None or atr_value <= 0:
        return (entry, entry)
    if direction > 0:
        stop = entry - stop_mult * atr_value
        target = entry + target_mult * atr_value
    else:
        stop = entry + stop_mult * atr_value
        target = entry - target_mult * atr_value
    return (stop, target)


def risk_units(pair, equity, risk_pct, atr_value, entry, stop_mult=1.5, max_units=500000):
    if atr_value is None or atr_value <= 0 or equity <= 0:
        return 0
    if pair.endswith('_USD'):
        stop_usd_per_unit = stop_mult * atr_value
    elif pair.startswith('USD_'):
        stop_usd_per_unit = stop_mult * atr_value / entry
    else:
        return 0
    units = int((equity * risk_pct / 100.0) / stop_usd_per_unit)
    if units > max_units:
        units = max_units
    if units < 0:
        units = 0
    return units


def usd_direction(pair, direction):
    """+1 if the position is long USD, -1 if short USD, 0 if unknown/neutral.
    USD_xxx long = long USD; xxx_USD long = short USD (long the base)."""
    if pair.startswith('USD_'):
        return 1 if direction > 0 else -1
    if pair.endswith('_USD'):
        return -1 if direction > 0 else 1
    return 0


# --- ATR trailing profit lock (2026-12-02, Adam via evolve gate) ----------
# Ratchets a stop to (best favourable price) -/+ atr_trail_mult * ATR_entry
# once the favourable move reaches atr_trail_arm_mult * ATR_entry. The stop
# only ever moves toward profit (peak tracking + clamp). Evaluated on the
# latest complete H4 candle extremes (high/low), because the paper loop
# marks on closes and a close-only trail cannot catch intra-candle
# give-back (verified on the 2026-12-01/02 AUD/NZD reversal). Disabled
# (atr_trail_mult <= 0) = no trailing, legacy behaviour.

def trail_peak_update(direction, peak_px, high, low):
    """Most favourable price seen so far (long: highest high; short: lowest low)."""
    if peak_px is None:
        return high if direction > 0 else low
    if direction > 0:
        return max(peak_px, high)
    return min(peak_px, low)


def trail_stop_px(direction, entry, peak_px, atr_value, trail_mult, arm_mult):
    """Trailed stop price, or None when disabled / not yet armed.

    Armed once the favourable move from entry reaches arm_mult * ATR.
    The stop sits trail_mult * ATR behind the best favourable price.
    """
    if not trail_mult or float(trail_mult) <= 0:
        return None
    if atr_value is None or float(atr_value) <= 0 or peak_px is None:
        return None
    atr_value = float(atr_value)
    fav = (peak_px - entry) if direction > 0 else (entry - peak_px)
    if fav < float(arm_mult or 0.0) * atr_value:
        return None
    if direction > 0:
        return peak_px - float(trail_mult) * atr_value
    return peak_px + float(trail_mult) * atr_value


def trail_ratchet(direction, old_stop, new_stop):
    """Clamp a trailed stop so it never loosens (long: only rises; short: only falls)."""
    if new_stop is None:
        return old_stop
    if old_stop is None:
        return new_stop
    return max(old_stop, new_stop) if direction > 0 else min(old_stop, new_stop)


def trail_crossed(direction, trail_stop, high, low):
    """True when the candle adverse extreme crossed the trailed stop."""
    if trail_stop is None:
        return False
    return low <= trail_stop if direction > 0 else high >= trail_stop


def trail_decision(pos, high, low, cfg):
    """One trailing-lock evaluation for an open position.

    Returns (peak_px, trail_stop, crossed). Pure: does not mutate pos.
    peak_px/trail_stop are the values to persist on the position when the
    lock is enabled; crossed=True means exit at trail_stop. When disabled
    (atr_trail_mult missing/<=0) returns (pos peak or entry, pos trail_stop,
    False) so callers can skip persistence and behaviour stays legacy.
    """
    direction = pos["direction"]
    entry = pos["entry"]
    trail_mult = (cfg or {}).get("atr_trail_mult", 0.0)
    peak_px = pos.get("peak_px", entry)
    old_stop = pos.get("trail_stop")
    if not trail_mult or float(trail_mult) <= 0:
        return peak_px, old_stop, False
    peak_px = trail_peak_update(direction, peak_px, high, low)
    new_stop = trail_stop_px(direction, entry, peak_px, pos.get("atr"),
                             trail_mult, (cfg or {}).get("atr_trail_arm_mult", 0.5))
    stop = trail_ratchet(direction, old_stop, new_stop)
    return peak_px, stop, trail_crossed(direction, stop, high, low)


# --- Lagged H1 trailing replay (2026-12-02, Grok; per Ariel "live in paper after proven") ----
# The same-candle rule in trail_decision() tests a candle's low against a stop
# raised by that SAME candle's high, which a real trailing stop cannot do
# (the order of extremes inside a candle is unknown) and whipsaws out most
# trades on H4 (walk-forward replay: lock is far worse than no-lock on 18/21 grid cells).
# trail_replay() instead walks candles IN ORDER (H1 inside H4 in the paper
# loop): a candle's low/high is tested only against the stop from EARLIER
# candles, then the candle's extreme raises the peak/stop for later ones.
# Stateless: recomputed from the entry every run, so it is idempotent and
# survives missed runs. lock_proof.py replays history with this exact rule.

def trail_fill(direction, stop, high, low):
    """Fill price of a crossed trailing stop: the stop, but never better than
    the candle's own range (a gap through the stop fills at the candle extreme)."""
    return min(stop, high) if direction > 0 else max(stop, low)


def trail_replay(pos, candles, cfg, check_from=None):
    """Replay a trailing stop over candles = [(time_iso, high, low), ...] that
    started after the entry, in time order.

    check_from: ISO time; candles starting before it only build the peak/stop
    (no exit check), used when the lock is enabled while a trade is open.
    Returns {'peak_px', 'trail_stop', 'crossed', 'exit_px', 'exit_time'}.
    Disabled (atr_trail_mult <= 0) -> never crossed."""
    d = pos["direction"]
    entry = pos["entry"]
    trail_mult = (cfg or {}).get("atr_trail_mult", 0.0)
    arm_mult = (cfg or {}).get("atr_trail_arm_mult", 0.5)
    peak, stop = entry, None
    out = {"peak_px": peak, "trail_stop": None, "crossed": False,
           "exit_px": None, "exit_time": None}
    if not trail_mult or float(trail_mult) <= 0:
        return out
    cf = (check_from or "")[:19]
    for t, hi, lo in candles:
        if stop is not None and (not cf or str(t)[:19] >= cf):
            if (lo <= stop) if d > 0 else (hi >= stop):
                out.update(peak_px=peak, trail_stop=stop, crossed=True,
                           exit_px=trail_fill(d, stop, hi, lo), exit_time=t)
                return out
        peak = trail_peak_update(d, peak, hi, lo)
        stop = trail_ratchet(d, stop, trail_stop_px(
            d, entry, peak, pos.get("atr"), trail_mult, arm_mult))
    out.update(peak_px=peak, trail_stop=stop)
    return out
