"""Strategy framework — common signal interface for both paper-trading arms.

Every strategy is built by a factory that takes keyword parameters and
returns a ``generate_signals(ohlc)`` callable::

    fn = make_strategy("ema_cross", fast=12, slow=26)
    signals = fn({"open": [...], "high": [...], "low": [...],
                  "close": [...], "volume": [...]})

``signals`` is the *desired position* per bar: ``+1`` long, ``-1`` short,
``0`` flat, same length as ``close``.  Strategies are stateful in the
mean-reversion sense (they hold the current position until the opposite
trigger fires) and return ``0`` during warm-up.  No look-ahead: the signal
at bar ``i`` uses only data up to ``i``.

Also in this module:

* ``combine_signals`` / ``composite_strategy`` — weighted-vote combining
  primitives the evolve loops use to propose novel composite formulas.
* ``sample_candidates`` — proposes fresh, randomised candidate specs for
  the evolve loop.  The false-positive gate is a *filter*, not a stopping
  condition: when nothing passes, the loop must keep trying with NEW
  candidates, and this sampler is how it does that (it excludes anything
  already tried and biases away from families that keep failing).

Strategy classes (``STRATEGY_CLASSES``, ``STRATEGY_CLASS_TAGS``): the
evolve loops must test and maintain strategies across the full range,
not one style — ``scalping`` (aggressive short-term), ``swing``
(mid-term), ``position`` (longer-term / buy-and-hold) and
``aggressive_growth`` (aggressive capital-gain, higher risk explicitly
quantified, still gated by the false-positive gate like everything
else).  ``strategies_by_class`` lists a class's families and
``sample_candidates(..., strategy_class=...)`` samples only from one
class's strategies and parameter ranges, so the loop can keep the best
candidate PER CLASS, not just one global best.
"""

# STANDING RULE (Adam, 2026-11-28): free APIs needing a signup are NEVER
# auto-registered; they go on the list for Adam to approve.  If a future
# candidate-generation idea needs a data API that requires an account,
# do NOT sign up for it — surface it (prompt/list, `needs_adam_approval:
# True` in the datasources catalog) and wait for Adam's approval.

import json
import random

from .advanced import kelly_fraction
from .indicators import (
    atr, bollinger, donchian, ema, macd, adx, rsi, roc, stochastic,
    williams_r, zscore,
)

__all__ = [
    "ema_cross", "macd_trend", "adx_trend", "rsi_mean_reversion",
    "bollinger_mean_reversion", "zscore_mean_reversion", "momentum",
    "donchian_breakout", "bollinger_squeeze_breakout", "atr_breakout",
    "atr_stop_target", "pairs_zscore",
    "rsi_ema_scalp", "swing_breakout", "position_trend",
    "aggressive_momentum_breakout",
    "combine_signals", "composite_strategy",
    "sample_candidates",
    "REGISTRY", "make_strategy",
    "STRATEGY_CLASSES", "STRATEGY_CLASS_TAGS",
    "strategies_by_class", "classes_of_strategy",
    "backtest_strategy", "class_metrics", "kelly_size_for",
]


def _closes(ohlc):
    try:
        closes = ohlc["close"]
    except (KeyError, TypeError):
        raise ValueError("ohlc must be a dict with a 'close' list")
    closes = [float(c) for c in closes]
    if not closes:
        raise ValueError("ohlc['close'] is empty")
    return closes


def _get(ohlc, key):
    if key not in ohlc or ohlc[key] is None:
        raise ValueError(f"ohlc is missing '{key}'")
    return [float(v) for v in ohlc[key]]


def _tag(fn, factory_name, params):
    """Attach the factory identity to a built strategy so the validation
    gate can re-run it with perturbed parameters (robustness check) and
    the trials record can name it."""
    fn.factory = factory_name
    fn.params = dict(params)
    return fn


# ---------------------------------------------------------------- strategies

def ema_cross(fast=12, slow=26):
    """EMA crossover.  Long when fast EMA > slow EMA, short otherwise.

    Signals are ``0`` for ``i <= slow`` and ``+/-1`` from ``slow + 1``
    onward — this matches the forex arm's evaluator
    (``forexbot-evolve.evaluate`` loops from ``slow + 1``), so the H4
    backtest reproduces exactly.
    """
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        n = len(closes)
        out = [0] * n
        if n <= slow + 1:
            return out
        ef = ema(closes, fast)
        es = ema(closes, slow)
        for i in range(slow + 1, n):
            out[i] = 1 if ef[i] > es[i] else -1
        return out
    return _tag(generate_signals, "ema_cross",
                {"fast": fast, "slow": slow})


def macd_trend(fast=12, slow=26, signal=9):
    """Long when the MACD line is above its signal line, short otherwise."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        m = macd(closes, fast, slow, signal)
        out = [0] * len(closes)
        for i in range(len(closes)):
            if m["signal"][i] is None:
                continue
            out[i] = 1 if m["macd"][i] > m["signal"][i] else -1
        return out
    return _tag(generate_signals, "macd_trend",
                {"fast": fast, "slow": slow, "signal": signal})


def adx_trend(fast=12, slow=26, adx_period=14, adx_threshold=25.0):
    """EMA-crossover direction, but only while ADX >= threshold; flat
    (0) in range conditions."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        highs = _get(ohlc, "high")
        lows = _get(ohlc, "low")
        n = len(closes)
        out = [0] * n
        if n <= slow + 1:
            return out
        ef = ema(closes, fast)
        es = ema(closes, slow)
        a = adx(highs, lows, closes, adx_period)["adx"]
        for i in range(slow + 1, n):
            if a[i] is None or a[i] < adx_threshold:
                out[i] = 0
            else:
                out[i] = 1 if ef[i] > es[i] else -1
        return out
    return _tag(generate_signals, "adx_trend",
                {"fast": fast, "slow": slow, "adx_period": adx_period,
                 "adx_threshold": adx_threshold})


def rsi_mean_reversion(period=14, oversold=30.0, overbought=70.0):
    """Long when RSI < oversold, short when RSI > overbought; hold the
    current position in between."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        r = rsi(closes, period)
        out = [0] * len(closes)
        pos = 0
        for i in range(len(closes)):
            if r[i] is None:
                out[i] = pos
                continue
            if r[i] < oversold:
                pos = 1
            elif r[i] > overbought:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "rsi_mean_reversion",
                {"period": period, "oversold": oversold,
                 "overbought": overbought})


def bollinger_mean_reversion(period=20, num_std=2.0):
    """Long when the close dips below the lower band, short when it pops
    above the upper band; hold in between."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        b = bollinger(closes, period, num_std)
        out = [0] * len(closes)
        pos = 0
        for i in range(len(closes)):
            if b["upper"][i] is None:
                out[i] = pos
                continue
            if closes[i] < b["lower"][i]:
                pos = 1
            elif closes[i] > b["upper"][i]:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "bollinger_mean_reversion",
                {"period": period, "num_std": num_std})


def zscore_mean_reversion(period=20, entry_z=2.0, exit_z=0.5):
    """Long when z < -entry_z, short when z > entry_z, flat when
    |z| < exit_z; hold otherwise."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        z = zscore(closes, period)
        out = [0] * len(closes)
        pos = 0
        for i in range(len(closes)):
            if z[i] is None:
                out[i] = pos
                continue
            if z[i] < -entry_z:
                pos = 1
            elif z[i] > entry_z:
                pos = -1
            elif abs(z[i]) < exit_z:
                pos = 0
            out[i] = pos
        return out
    return _tag(generate_signals, "zscore_mean_reversion",
                {"period": period, "entry_z": entry_z, "exit_z": exit_z})


def momentum(rsi_period=14, stoch_period=14, roc_period=12,
             rsi_threshold=55.0):
    """Composite momentum: +1 vote each for RSI > threshold, Stochastic %K
    > 50, ROC > 0 (and the mirror for shorts).  Long when >= 2 bull votes,
    short when >= 2 bear votes, hold otherwise."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        highs = _get(ohlc, "high")
        lows = _get(ohlc, "low")
        n = len(closes)
        r = rsi(closes, rsi_period)
        st = stochastic(highs, lows, closes, stoch_period)
        rc = roc(closes, roc_period)
        out = [0] * n
        pos = 0
        for i in range(n):
            bull = bear = 0
            if r[i] is not None:
                bull += 1 if r[i] > rsi_threshold else 0
                bear += 1 if r[i] < 100.0 - rsi_threshold else 0
            if st["k"][i] is not None:
                bull += 1 if st["k"][i] > 50 else 0
                bear += 1 if st["k"][i] < 50 else 0
            if rc[i] is not None:
                bull += 1 if rc[i] > 0 else 0
                bear += 1 if rc[i] < 0 else 0
            if bull >= 2:
                pos = 1
            elif bear >= 2:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "momentum",
                {"rsi_period": rsi_period, "stoch_period": stoch_period,
                 "roc_period": roc_period, "rsi_threshold": rsi_threshold})


def donchian_breakout(period=20):
    """Long when the close breaks above the highest high of the previous
    ``period`` bars, short when it breaks below the lowest low.  The
    breakout is measured against bars *before* the current bar, so there
    is no look-ahead."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        highs = _get(ohlc, "high")
        lows = _get(ohlc, "low")
        n = len(closes)
        out = [0] * n
        pos = 0
        for i in range(period, n):
            upper = max(highs[i - period:i])
            lower = min(lows[i - period:i])
            if closes[i] > upper:
                pos = 1
            elif closes[i] < lower:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "donchian_breakout",
                {"period": period})


def bollinger_squeeze_breakout(period=20, num_std=2.0, lookback=60,
                               squeeze_pct=10.0):
    """Trade breakouts out of a Bollinger squeeze: a squeeze is when the
    bandwidth is in the lowest ``squeeze_pct`` percent of the last
    ``lookback`` bars.  While squeezed, a close above the upper band goes
    long and below the lower band goes short; hold otherwise."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        b = bollinger(closes, period, num_std)
        n = len(closes)
        out = [0] * n
        pos = 0
        for i in range(n):
            if b["upper"][i] is None:
                out[i] = pos
                continue
            bw = (b["upper"][i] - b["lower"][i]) / b["middle"][i] \
                if b["middle"][i] else 0.0
            hist = []
            for j in range(max(period - 1, i - lookback + 1), i + 1):
                if b["upper"][j] is not None and b["middle"][j]:
                    hist.append((b["upper"][j] - b["lower"][j])
                                / b["middle"][j])
            squeezed = False
            if len(hist) >= 10:
                rank = sum(1 for v in hist if v < bw) / len(hist)
                squeezed = rank * 100.0 <= squeeze_pct
            if squeezed:
                if closes[i] > b["upper"][i]:
                    pos = 1
                elif closes[i] < b["lower"][i]:
                    pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "bollinger_squeeze_breakout",
                {"period": period, "num_std": num_std,
                 "lookback": lookback, "squeeze_pct": squeeze_pct})


def atr_stop_target(entry, atr_value, direction, stop_mult=2.0,
                    target_mult=3.0):
    """ATR-based stop/target for a position opened at ``entry``.
    Returns ``(stop, target)``."""
    stop = entry - direction * stop_mult * atr_value
    target = entry + direction * target_mult * atr_value
    return (stop, target)


def atr_breakout(period=14, atr_mult=0.5, stop_mult=2.0, target_mult=3.0):
    """Volatility breakout: long when the close breaks above the previous
    bar's high plus ``atr_mult`` * ATR, short when it breaks below the
    previous bar's low minus ``atr_mult`` * ATR.  Stops/targets for a
    filled position come from ``atr_stop_target``."""
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        highs = _get(ohlc, "high")
        lows = _get(ohlc, "low")
        n = len(closes)
        out = [0] * n
        a = atr(highs, lows, closes, period)
        pos = 0
        for i in range(1, n):
            if a[i - 1] is None:
                out[i] = pos
                continue
            if closes[i] > highs[i - 1] + atr_mult * a[i - 1]:
                pos = 1
            elif closes[i] < lows[i - 1] - atr_mult * a[i - 1]:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "atr_breakout",
                {"period": period, "atr_mult": atr_mult,
                 "stop_mult": stop_mult, "target_mult": target_mult})


def pairs_zscore(lookback=20, entry_z=2.0, exit_z=0.5, hedge_ratio=None):
    """Cointegration pair strategy.  The ``ohlc`` dict must carry the
    second leg as ``close2`` (with ``high2``/``low2`` optional — only the
    closes are used).  The spread is ``close - hedge_ratio * close2``
    (hedge ratio estimated by OLS when not given); trade it mean-reverting
    on its rolling z-score: long the spread when z < -entry_z, short it
    when z > entry_z, flat when |z| < exit_z.  The returned signals are
    the *spread* position (+1 = long leg A / short leg B)."""
    def generate_signals(ohlc):
        a = _closes(ohlc)
        if "close2" not in ohlc:
            raise ValueError("pairs_zscore needs ohlc['close2'] (leg B)")
        b = [float(v) for v in ohlc["close2"]]
        if len(a) != len(b):
            raise ValueError("close and close2 must have equal length")
        n = len(a)
        if hedge_ratio is None:
            ma = sum(a) / n
            mb = sum(b) / n
            var_b = sum((v - mb) ** 2 for v in b)
            beta = (sum((x - mb) * (y - ma) for x, y in zip(b, a)) / var_b
                    if var_b != 0 else 1.0)
        else:
            beta = float(hedge_ratio)
        spread = [x - beta * y for x, y in zip(a, b)]
        z = zscore(spread, lookback)
        out = [0] * n
        pos = 0
        for i in range(n):
            if z[i] is None:
                out[i] = pos
                continue
            if z[i] < -entry_z:
                pos = 1
            elif z[i] > entry_z:
                pos = -1
            elif abs(z[i]) < exit_z:
                pos = 0
            out[i] = pos
        return out
    return _tag(generate_signals, "pairs_zscore",
                {"lookback": lookback, "entry_z": entry_z,
                 "exit_z": exit_z, "hedge_ratio": hedge_ratio})


# ------------------------------------------------- class-native strategies
# One native strategy per strategy class (see STRATEGY_CLASSES below).
# These exist so each class has at least one strategy built for its
# horizon and risk profile, not just a re-parameterised generic one.

def rsi_ema_scalp(fast=5, slow=13, rsi_period=7, rsi_long_max=70.0,
                  rsi_short_min=30.0, stop_mult=1.0, target_mult=1.5):
    """SCALPING-native: fast EMA cross filtered by RSI, with tight ATR
    stops.  Long when fast EMA > slow EMA and RSI < ``rsi_long_max``
    (don't chase an overbought spike); short on the mirror.  The
    ``stop_mult`` / ``target_mult`` params are the ATR stop/target
    multiples the caller applies via ``atr_stop_target`` when it opens
    a position — tight (1.0x / 1.5x) because scalping lives on many
    small wins and cannot afford to let a loser run.  Typical holding:
    minutes to hours; turnover is the highest of any class.
    """
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        n = len(closes)
        out = [0] * n
        if n <= slow + 1:
            return out
        ef = ema(closes, fast)
        es = ema(closes, slow)
        r = rsi(closes, rsi_period)
        pos = 0
        for i in range(slow + 1, n):
            if r[i] is None:
                out[i] = pos
                continue
            if ef[i] > es[i] and r[i] < rsi_long_max:
                pos = 1
            elif ef[i] < es[i] and r[i] > rsi_short_min:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "rsi_ema_scalp",
                {"fast": fast, "slow": slow, "rsi_period": rsi_period,
                 "rsi_long_max": rsi_long_max,
                 "rsi_short_min": rsi_short_min,
                 "stop_mult": stop_mult, "target_mult": target_mult})


def swing_breakout(period=20, adx_period=14, adx_threshold=20.0,
                   macd_fast=12, macd_slow=26, macd_signal=9):
    """SWING-native: Donchian breakout confirmed by trend strength and
    direction.  Long on an upside breakout only while ADX >= threshold
    (a real trend, not a range poke) and MACD is above its signal line;
    short on the mirror.  Flat otherwise — a swing strategy that
    waits out ranges instead of chopping in them.  Typical holding:
    days to weeks.
    """
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        highs = _get(ohlc, "high")
        lows = _get(ohlc, "low")
        n = len(closes)
        out = [0] * n
        if n <= period:
            return out
        a = adx(highs, lows, closes, adx_period)["adx"]
        m = macd(closes, macd_fast, macd_slow, macd_signal)
        pos = 0
        for i in range(period, n):
            if a[i] is None or m["signal"][i] is None:
                out[i] = pos
                continue
            upper = max(highs[i - period:i])
            lower = min(lows[i - period:i])
            strong = a[i] >= adx_threshold
            if closes[i] > upper and strong \
                    and m["macd"][i] > m["signal"][i]:
                pos = 1
            elif closes[i] < lower and strong \
                    and m["macd"][i] < m["signal"][i]:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "swing_breakout",
                {"period": period, "adx_period": adx_period,
                 "adx_threshold": adx_threshold,
                 "macd_fast": macd_fast, "macd_slow": macd_slow,
                 "macd_signal": macd_signal})


def position_trend(fast=50, slow=200, adx_period=14, adx_threshold=25.0):
    """POSITION-native: slow EMA trend, long/flat only (buy-and-hold
    character — it never shorts).  Long when the fast EMA is above the
    slow EMA and ADX confirms a trend; flat otherwise, so it sits in
    cash through ranges and drawdowns instead of trading them.  Typical
    holding: weeks to months.  Lowest turnover of any class.
    """
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        highs = _get(ohlc, "high")
        lows = _get(ohlc, "low")
        n = len(closes)
        out = [0] * n
        if n <= slow + 1:
            return out
        ef = ema(closes, fast)
        es = ema(closes, slow)
        a = adx(highs, lows, closes, adx_period)["adx"]
        for i in range(slow + 1, n):
            if a[i] is None or a[i] < adx_threshold:
                out[i] = 0
            else:
                out[i] = 1 if ef[i] > es[i] else 0
        return out
    return _tag(generate_signals, "position_trend",
                {"fast": fast, "slow": slow, "adx_period": adx_period,
                 "adx_threshold": adx_threshold})


def aggressive_momentum_breakout(period=14, atr_mult=0.5, roc_period=12,
                                 rsi_period=14, rsi_threshold=55.0,
                                 kelly_frac=0.5, kelly_cap=0.25,
                                 risk_per_trade_pct=2.0):
    """AGGRESSIVE-GROWTH-native: volatility breakout with momentum
    confirmation, sized by Kelly.  Long on an ATR breakout while ROC >
    0 and RSI > threshold; short on the mirror.  Aggression is in the
    strategy and its sizing, NOT in skipping validation: this strategy
    must pass the same false-positive gate as every other, and its
    risk is explicitly quantified — ``kelly_frac`` (fraction of full
    Kelly, 0.5 = half-Kelly by default), ``kelly_cap`` (max fraction
    of capital per position) and ``risk_per_trade_pct`` (max loss per
    trade as % of capital).  The caller sizes positions with
    ``kelly_size_for``; the signal itself stays +/-1/0.  Typical
    holding: hours to days; highest variance of any class.
    """
    def generate_signals(ohlc):
        closes = _closes(ohlc)
        highs = _get(ohlc, "high")
        lows = _get(ohlc, "low")
        n = len(closes)
        out = [0] * n
        a = atr(highs, lows, closes, period)
        rc = roc(closes, roc_period)
        r = rsi(closes, rsi_period)
        pos = 0
        for i in range(1, n):
            if a[i - 1] is None or rc[i] is None or r[i] is None:
                out[i] = pos
                continue
            bull = (closes[i] > highs[i - 1] + atr_mult * a[i - 1]
                    and rc[i] > 0 and r[i] > rsi_threshold)
            bear = (closes[i] < lows[i - 1] - atr_mult * a[i - 1]
                    and rc[i] < 0 and r[i] < 100.0 - rsi_threshold)
            if bull:
                pos = 1
            elif bear:
                pos = -1
            out[i] = pos
        return out
    return _tag(generate_signals, "aggressive_momentum_breakout",
                {"period": period, "atr_mult": atr_mult,
                 "roc_period": roc_period, "rsi_period": rsi_period,
                 "rsi_threshold": rsi_threshold,
                 "kelly_frac": kelly_frac, "kelly_cap": kelly_cap,
                 "risk_per_trade_pct": risk_per_trade_pct})


# ---------------------------------------------------------------- combining

def combine_signals(signals_list, weights=None):
    """Weighted vote of per-bar signal lists into one position list.

    Each list holds +1/-1/0 per bar.  The weighted sum is normalised by
    the sum of |weights|; the combined position is +1 when the sum > 0,
    -1 when < 0, 0 when exactly 0.  All lists must have equal length.
    """
    if not signals_list:
        raise ValueError("signals_list is empty")
    n = len(signals_list[0])
    for s in signals_list:
        if len(s) != n:
            raise ValueError("all signal lists must have equal length")
    if weights is None:
        weights = [1.0] * len(signals_list)
    if len(weights) != len(signals_list):
        raise ValueError("weights must match signals_list")
    total = sum(abs(w) for w in weights)
    if total == 0:
        raise ValueError("weights sum to zero")
    out = []
    for i in range(n):
        score = sum(w * s[i] for w, s in zip(weights, signals_list))
        out.append(1 if score > 0 else (-1 if score < 0 else 0))
    return out


def composite_strategy(name, components):
    """Build one strategy from ``components`` — a list of
    ``(strategy_fn, weight)`` pairs (``strategy_fn`` is a built
    ``generate_signals`` callable).  The composite's signal at each bar is
    the weighted vote of its components via ``combine_signals``.

    The returned callable carries ``.factory = "composite"``,
    ``.params = {"name": name}`` and ``.components`` (the component
    factories/params, for the trials record).
    """
    if not components:
        raise ValueError("components is empty")
    fns = [fn for fn, _ in components]
    weights = [w for _, w in components]

    def generate_signals(ohlc):
        sigs = [fn(ohlc) for fn in fns]
        return combine_signals(sigs, weights)

    fn = _tag(generate_signals, "composite", {"name": name})
    fn.components = [
        {"factory": getattr(f, "factory", "unknown"),
         "params": dict(getattr(f, "params", {})),
         "weight": w} for f, w in components]
    return fn


# ---------------------------------------------------------------- registry

REGISTRY = {
    "ema_cross": ema_cross,
    "macd_trend": macd_trend,
    "adx_trend": adx_trend,
    "rsi_mean_reversion": rsi_mean_reversion,
    "bollinger_mean_reversion": bollinger_mean_reversion,
    "zscore_mean_reversion": zscore_mean_reversion,
    "momentum": momentum,
    "donchian_breakout": donchian_breakout,
    "bollinger_squeeze_breakout": bollinger_squeeze_breakout,
    "atr_breakout": atr_breakout,
    "pairs_zscore": pairs_zscore,
    "rsi_ema_scalp": rsi_ema_scalp,
    "swing_breakout": swing_breakout,
    "position_trend": position_trend,
    "aggressive_momentum_breakout": aggressive_momentum_breakout,
}


def make_strategy(name, **params):
    """Build a strategy by name: ``make_strategy("ema_cross", fast=12)``.
    Raises ``KeyError`` for an unknown name."""
    if name not in REGISTRY:
        raise KeyError(f"unknown strategy: {name!r} "
                       f"(known: {sorted(REGISTRY)})")
    return REGISTRY[name](**params)


# --------------------------------------------------------- strategy classes
# Each class is {name, horizon, description, risk_profile,
# typical_holding, turnover, parameter_ranges}.  ``parameter_ranges``
# gives the class-appropriate parameter ranges per family — the same
# family can sit in several classes with different ranges (e.g.
# ema_cross is scalping with fast=3..8 / slow=9..20, swing with
# fast=10..20 / slow=30..60, position with slow=50..200).  The
# sampler uses these ranges when ``strategy_class`` is given.

STRATEGY_CLASSES = {
    "scalping": {
        "name": "scalping",
        "horizon": "minutes to hours",
        "description": "Aggressive short-term quick trading: fast "
                       "signals, tight ATR stops, many small wins; "
                       "lives or dies on turnover and cost control.",
        "risk_profile": "high turnover, small wins/losses per trade; "
                        "spread/fees dominate, so costs must be in "
                        "the backtest",
        "typical_holding": "minutes to hours",
        "turnover": "high (multiple trades per day)",
        "parameter_ranges": {
            "ema_cross": {"fast": (3, 8), "slow": (9, 20)},
            "rsi_mean_reversion": {"period": (5, 10),
                                   "oversold": (25.0, 35.0),
                                   "overbought": (65.0, 75.0)},
            "bollinger_mean_reversion": {"period": (10, 20),
                                         "num_std": (1.5, 2.5)},
            "momentum": {"rsi_period": (5, 10), "stoch_period": (5, 10),
                         "roc_period": (3, 8),
                         "rsi_threshold": (50.0, 60.0)},
            "atr_breakout": {"period": (5, 10), "atr_mult": (0.25, 0.75),
                             "stop_mult": (0.5, 1.5),
                             "target_mult": (1.0, 2.0)},
            "rsi_ema_scalp": {"fast": (3, 8), "slow": (9, 20),
                              "rsi_period": (5, 10),
                              "rsi_long_max": (60.0, 75.0),
                              "rsi_short_min": (25.0, 40.0),
                              "stop_mult": (0.5, 1.5),
                              "target_mult": (1.0, 2.0)},
        },
    },
    "swing": {
        "name": "swing",
        "horizon": "days to weeks",
        "description": "Mid-term trading: MACD/ADX trend plus Donchian "
                       "breakout; holds through noise, exits on trend "
                       "failure.",
        "risk_profile": "moderate; trend-following whipsaw in ranges "
                        "is the main failure mode (see failure_analysis)",
        "typical_holding": "days to weeks",
        "turnover": "medium (a few trades per week)",
        "parameter_ranges": {
            "ema_cross": {"fast": (10, 20), "slow": (30, 60)},
            "macd_trend": {"fast": (8, 16), "slow": (20, 35),
                           "signal": (5, 15)},
            "adx_trend": {"fast": (8, 20), "slow": (30, 50),
                          "adx_period": (10, 21),
                          "adx_threshold": (20.0, 30.0)},
            "rsi_mean_reversion": {"period": (10, 21),
                                   "oversold": (20.0, 35.0),
                                   "overbought": (65.0, 80.0)},
            "bollinger_mean_reversion": {"period": (15, 30),
                                         "num_std": (1.5, 3.0)},
            "zscore_mean_reversion": {"period": (15, 40),
                                      "entry_z": (1.5, 3.0),
                                      "exit_z": (0.0, 1.0)},
            "momentum": {"rsi_period": (10, 21),
                         "stoch_period": (10, 21),
                         "roc_period": (8, 20),
                         "rsi_threshold": (50.0, 60.0)},
            "donchian_breakout": {"period": (15, 40)},
            "bollinger_squeeze_breakout": {"period": (15, 30),
                                           "num_std": (1.5, 3.0),
                                           "lookback": (30, 90),
                                           "squeeze_pct": (5.0, 20.0)},
            "atr_breakout": {"period": (10, 21), "atr_mult": (0.25, 1.0),
                             "stop_mult": (1.0, 3.0),
                             "target_mult": (2.0, 5.0)},
            "pairs_zscore": {"lookback": (15, 40), "entry_z": (1.5, 3.0),
                             "exit_z": (0.0, 1.0)},
            "swing_breakout": {"period": (15, 40), "adx_period": (10, 21),
                               "adx_threshold": (15.0, 30.0),
                               "macd_fast": (8, 16),
                               "macd_slow": (20, 35),
                               "macd_signal": (5, 15)},
        },
    },
    "position": {
        "name": "position",
        "horizon": "weeks to months",
        "description": "Longer-term position trading / buy-and-hold: "
                       "slow trend plus valuation-aware patience; "
                       "sits in cash through ranges and drawdowns.",
        "risk_profile": "low turnover, large per-trade moves; exposed "
                        "to regime shifts and drawdown depth",
        "typical_holding": "weeks to months",
        "turnover": "low (a few trades per month)",
        "parameter_ranges": {
            "ema_cross": {"fast": (20, 50), "slow": (50, 200)},
            "macd_trend": {"fast": (12, 26), "slow": (26, 60),
                           "signal": (9, 18)},
            "adx_trend": {"fast": (20, 50), "slow": (50, 200),
                          "adx_period": (14, 21),
                          "adx_threshold": (25.0, 35.0)},
            "zscore_mean_reversion": {"period": (20, 60),
                                      "entry_z": (1.5, 3.0),
                                      "exit_z": (0.0, 1.0)},
            "donchian_breakout": {"period": (40, 90)},
            "pairs_zscore": {"lookback": (20, 60), "entry_z": (1.5, 3.0),
                             "exit_z": (0.0, 1.0)},
            "position_trend": {"fast": (20, 50), "slow": (100, 200),
                               "adx_period": (14, 21),
                               "adx_threshold": (20.0, 35.0)},
        },
    },
    "aggressive_growth": {
        "name": "aggressive_growth",
        "horizon": "hours to days",
        "description": "Aggressive capital-gain strategies: higher "
                       "risk, higher return, maximising gain via "
                       "momentum / volatility breakouts with "
                       "Kelly-sized positions.  Risk is explicitly "
                       "quantified (Kelly fraction, cap, max loss per "
                       "trade) and every candidate must still pass "
                       "the false-positive gate — aggression is in "
                       "the strategy, never in skipping validation.",
        "risk_profile": "highest variance of any class; large wins "
                        "and large losses; Kelly sizing caps the "
                        "downside per trade but not the drawdown",
        "typical_holding": "hours to days",
        "turnover": "high (breakout-driven, concentrated)",
        "parameter_ranges": {
            "momentum": {"rsi_period": (7, 14), "stoch_period": (7, 14),
                         "roc_period": (5, 12),
                         "rsi_threshold": (55.0, 65.0)},
            "donchian_breakout": {"period": (10, 30)},
            "bollinger_squeeze_breakout": {"period": (10, 20),
                                           "num_std": (1.5, 2.5),
                                           "lookback": (30, 60),
                                           "squeeze_pct": (5.0, 15.0)},
            "atr_breakout": {"period": (7, 14), "atr_mult": (0.5, 1.5),
                             "stop_mult": (1.0, 2.0),
                             "target_mult": (3.0, 6.0)},
            "aggressive_momentum_breakout": {
                "period": (7, 14), "atr_mult": (0.5, 1.5),
                "roc_period": (5, 12), "rsi_period": (7, 14),
                "rsi_threshold": (55.0, 65.0), "kelly_frac": (0.25, 1.0),
                "kelly_cap": (0.1, 0.25),
                "risk_per_trade_pct": (1.0, 3.0)},
        },
    },
}

# Which classes each REGISTRY strategy belongs to.  A strategy may
# belong to more than one class — the class is fixed by its parameter
# range (see STRATEGY_CLASSES[...]["parameter_ranges"]), not by name
# alone.  Every REGISTRY entry must appear here (enforced by tests).
STRATEGY_CLASS_TAGS = {
    "ema_cross": ["scalping", "swing", "position"],
    "macd_trend": ["swing", "position"],
    "adx_trend": ["swing", "position"],
    "rsi_mean_reversion": ["scalping", "swing"],
    "bollinger_mean_reversion": ["scalping", "swing"],
    "zscore_mean_reversion": ["swing", "position"],
    "momentum": ["scalping", "swing", "aggressive_growth"],
    "donchian_breakout": ["swing", "position", "aggressive_growth"],
    "bollinger_squeeze_breakout": ["swing", "aggressive_growth"],
    "atr_breakout": ["scalping", "swing", "aggressive_growth"],
    "pairs_zscore": ["swing", "position"],
    "rsi_ema_scalp": ["scalping"],
    "swing_breakout": ["swing"],
    "position_trend": ["position"],
    "aggressive_momentum_breakout": ["aggressive_growth"],
}


def strategies_by_class(class_name):
    """Return the REGISTRY family names belonging to ``class_name``.
    Raises ``ValueError`` for an unknown class."""
    if class_name not in STRATEGY_CLASSES:
        raise ValueError(f"unknown strategy class: {class_name!r} "
                         f"(known: {sorted(STRATEGY_CLASSES)})")
    return [name for name, classes in STRATEGY_CLASS_TAGS.items()
            if class_name in classes]


def classes_of_strategy(name):
    """Return the classes a strategy belongs to.  Raises ``KeyError``
    for an unknown strategy."""
    if name not in REGISTRY:
        raise KeyError(f"unknown strategy: {name!r}")
    return list(STRATEGY_CLASS_TAGS.get(name, []))


def kelly_size_for(strategy_fn, win_rate, avg_win, avg_loss):
    """Kelly-sized position fraction for a built strategy.

    ``win_rate`` / ``avg_win`` / ``avg_loss`` come from the strategy's
    backtest (``avg_loss`` is negative, as ``backtest`` reports it).
    The strategy's own ``kelly_frac`` / ``kelly_cap`` params (only
    ``aggressive_momentum_breakout`` carries them; anything else gets
    half-Kelly capped at 0.25) set the fraction and cap.  Returns 0.0
    when the edge is non-positive — Kelly says don't bet.  This is
    the explicit risk quantification for the aggressive_growth class.
    """
    params = getattr(strategy_fn, "params", {}) or {}
    frac = float(params.get("kelly_frac", 0.5))
    cap = float(params.get("kelly_cap", 0.25))
    if not (0.0 < win_rate < 1.0) or avg_win <= 0 or avg_loss >= 0:
        return 0.0
    payoff = avg_win / abs(avg_loss)
    return kelly_fraction(win_rate, payoff, fraction=frac, cap=cap)


def class_metrics(result):
    """Per-class performance metrics from a backtest result dict —
    win rate, profit factor, max drawdown and turnover — in one place
    so the evolve loop can compare candidates within a class and keep
    the best PER CLASS.  Returns ``{}`` for a result without trades.
    """
    if not result or not result.get("n_trades"):
        return {}
    return {
        "win_rate": result.get("win_rate", 0.0),
        "profit_factor": result.get("profit_factor", 0.0),
        "max_drawdown": result.get("max_drawdown", 0.0),
        "turnover": result.get("turnover", 0.0),
        "n_trades": result.get("n_trades", 0),
        "total_pnl": result.get("total_pnl", 0.0),
        "expectancy": result.get("expectancy", 0.0),
    }


def backtest_strategy(name, ohlc, cost=None, bars_per_year=None,
                      **params):
    """Build strategy ``name`` with ``params``, run it through the
    shared backtester, and return the result with its class attached:
    ``result["strategy"]`` is the name, ``result["strategy_class"]``
    is its primary class (first tag in ``STRATEGY_CLASS_TAGS``) and
    ``result["classes"]`` is the full tag list, so the evolve loop can
    keep the best per class.  ``result["turnover"]`` and
    ``result["signal_changes"]`` come from the backtester.
    """
    from .backtest import backtest  # local import: backtest is standalone
    fn = make_strategy(name, **params)
    signals = fn(ohlc)
    result = backtest(ohlc, signals, cost=cost,
                      bars_per_year=bars_per_year,
                      strategy_class=classes_of_strategy(name)[0])
    result["strategy"] = name
    result["classes"] = classes_of_strategy(name)
    result["params"] = dict(getattr(fn, "params", {}))
    return result


# ---------------------------------------------------------------- candidate sampling
# Sane parameter ranges per family.  The sampler randomises inside these so
# the evolve loop explores the space instead of re-trying a handful of
# hand-picked sets.

_PARAM_RANGES = {
    "ema_cross": {"fast": (3, 20), "slow": (21, 60)},
    "macd_trend": {"fast": (6, 16), "slow": (20, 35), "signal": (5, 15)},
    "adx_trend": {"fast": (5, 20), "slow": (21, 50), "adx_period": (10, 21),
                  "adx_threshold": (20.0, 35.0)},
    "rsi_mean_reversion": {"period": (7, 21), "oversold": (20.0, 35.0),
                           "overbought": (65.0, 80.0)},
    "bollinger_mean_reversion": {"period": (10, 30), "num_std": (1.5, 3.0)},
    "zscore_mean_reversion": {"period": (10, 40), "entry_z": (1.5, 3.0),
                              "exit_z": (0.0, 1.0)},
    "momentum": {"rsi_period": (7, 21), "stoch_period": (7, 21),
                 "roc_period": (5, 20), "rsi_threshold": (50.0, 60.0)},
    "donchian_breakout": {"period": (10, 55)},
    "bollinger_squeeze_breakout": {"period": (10, 30), "num_std": (1.5, 3.0),
                                   "lookback": (30, 90),
                                   "squeeze_pct": (5.0, 20.0)},
    "atr_breakout": {"period": (7, 21), "atr_mult": (0.25, 1.5),
                     "stop_mult": (1.0, 3.0), "target_mult": (2.0, 5.0)},
    "pairs_zscore": {"lookback": (10, 40), "entry_z": (1.5, 3.0),
                     "exit_z": (0.0, 1.0)},
    "rsi_ema_scalp": {"fast": (3, 8), "slow": (9, 20),
                      "rsi_period": (5, 10), "rsi_long_max": (60.0, 75.0),
                      "rsi_short_min": (25.0, 40.0),
                      "stop_mult": (0.5, 1.5), "target_mult": (1.0, 2.0)},
    "swing_breakout": {"period": (15, 40), "adx_period": (10, 21),
                       "adx_threshold": (15.0, 30.0),
                       "macd_fast": (8, 16), "macd_slow": (20, 35),
                       "macd_signal": (5, 15)},
    "position_trend": {"fast": (20, 50), "slow": (100, 200),
                       "adx_period": (14, 21),
                       "adx_threshold": (20.0, 35.0)},
    "aggressive_momentum_breakout": {
        "period": (7, 14), "atr_mult": (0.5, 1.5), "roc_period": (5, 12),
        "rsi_period": (7, 14), "rsi_threshold": (55.0, 65.0),
        "kelly_frac": (0.25, 1.0), "kelly_cap": (0.1, 0.25),
        "risk_per_trade_pct": (1.0, 3.0)},
}

# Which params are integers (the rest are floats).
_INT_PARAMS = {"fast", "slow", "signal", "adx_period", "period",
               "rsi_period", "stoch_period", "roc_period", "lookback",
               "macd_fast", "macd_slow", "macd_signal"}


def _sample_params(rng, family, ranges=None):
    params = {}
    for key, (lo, hi) in (ranges or _PARAM_RANGES[family]).items():
        if key in _INT_PARAMS:
            params[key] = rng.randint(int(lo), int(hi))
        else:
            params[key] = round(rng.uniform(lo, hi), 2)
    if family in ("ema_cross", "rsi_ema_scalp", "position_trend") \
            and params["slow"] <= params["fast"]:
        params["slow"] = params["fast"] + rng.randint(5, 30)
    if family in ("macd_trend", "adx_trend") \
            and params["slow"] <= params["fast"]:
        params["slow"] = params["fast"] + rng.randint(5, 20)
    if family == "swing_breakout" \
            and params["macd_slow"] <= params["macd_fast"]:
        params["macd_slow"] = params["macd_fast"] + rng.randint(5, 20)
    if family == "rsi_ema_scalp" \
            and params["rsi_short_min"] >= params["rsi_long_max"]:
        params["rsi_short_min"] = max(
            5.0, round(params["rsi_long_max"] - 30.0, 2))
    if family == "rsi_mean_reversion" \
            and params["overbought"] <= params["oversold"]:
        params["overbought"] = params["oversold"] + rng.randint(30, 45)
    return params


def _spec_key(spec):
    # params may be None for composites (they carry "components"
    # instead); default to {} and include the components in the key so
    # different composites do not collide on one shared key.
    params = spec.get("params") or {}
    components = spec.get("components") or []
    return (spec.get("family"),
            tuple(sorted((k, v) for k, v in params.items()
                         if k != "components")),
            json.dumps(components, sort_keys=True, default=str))


def sample_candidates(families=None, rng=None, tried=None, n=6,
                      strategy_class=None):
    """Propose ``n`` fresh candidate specs for the evolve loop.

    Each spec is ``{'family': <name>, 'params': {...}}`` (composite specs
    carry ``'components': [{'family', 'params', 'weight'}, ...]`` instead
    of a flat ``params`` dict — build the callable with
    ``composite_strategy``).  Specs sampled for a class carry
    ``'strategy_class': <class>`` so the trials record and the loop can
    keep the best PER CLASS.

    Rules (the keep-trying rule: the gate filters, it never stops the
    search, so a stuck loop needs *new* candidates every cycle):

    * parameters are randomised inside sane per-family ranges;
    * any candidate whose (family, params) already appears in ``tried``
      (a set/list of specs or of ``(family, params)`` keys, e.g. built
      from the trials record) is excluded — never re-try the same thing;
    * if one family accounts for more than half of the ``tried`` failures,
      it is sampled with lower probability and other families instead;
    * sometimes a ``composite`` candidate is proposed, built from two
      different families via ``composite_strategy``.

    ``strategy_class`` restricts sampling to that class's strategies
    and parameter ranges (``STRATEGY_CLASSES[class]``): the pool is the
    class's families (intersected with ``families`` when given) and
    each family's class-specific ranges replace the global ones.
    Raises ``ValueError`` for an unknown class.

    ``rng`` may be a ``random.Random`` instance or an int seed (reproducible
    runs); a fresh ``Random`` is used when omitted.
    """
    if isinstance(rng, int):
        rng = random.Random(rng)
    elif rng is None:
        rng = random.Random()
    class_ranges = None
    if strategy_class is not None:
        if strategy_class not in STRATEGY_CLASSES:
            raise ValueError(
                f"unknown strategy class: {strategy_class!r} "
                f"(known: {sorted(STRATEGY_CLASSES)})")
        class_families = set(strategies_by_class(strategy_class))
        class_ranges = STRATEGY_CLASSES[strategy_class][
            "parameter_ranges"]
        pool = [f for f in (families or class_families)
                if f in class_families and f in _PARAM_RANGES]
    else:
        pool = list(families) if families else [f for f in _PARAM_RANGES]
        pool = [f for f in pool if f in _PARAM_RANGES]
    if not pool:
        raise ValueError("no known families to sample from")

    def _params_for(family):
        ranges = None
        if class_ranges is not None:
            ranges = class_ranges.get(family)
        return _sample_params(rng, family, ranges=ranges)

    tried_keys = set()
    tried_families = []
    for item in (tried or []):
        if isinstance(item, dict):
            tried_keys.add(_spec_key(item))
            tried_families.append(item.get("family"))
        elif isinstance(item, (tuple, list)) and len(item) == 2:
            tried_keys.add((item[0], tuple(sorted(item[1].items()))
                            if isinstance(item[1], dict) else item[1]))
            tried_families.append(item[0])
    # Families that dominate the failure record get down-weighted.
    weights = {f: 1.0 for f in pool}
    if tried_families:
        total = len(tried_families)
        for f in pool:
            share = tried_families.count(f) / total
            if share > 0.5:
                weights[f] = 0.25

    out = []
    attempts = 0
    while len(out) < n and attempts < n * 60:
        attempts += 1
        # ~25% of the time propose a composite of two different families.
        if rng.random() < 0.25 and len(pool) >= 2:
            f1, f2 = rng.sample(pool, 2)
            spec = {"family": "composite",
                    "components": [
                        {"family": f1, "params": _params_for(f1),
                         "weight": 1.0},
                        {"family": f2, "params": _params_for(f2),
                         "weight": round(rng.uniform(0.5, 1.5), 2)},
                    ]}
            if strategy_class is not None:
                spec["strategy_class"] = strategy_class
            # Use _spec_key (same key the tried-records path builds)
            # so a composite already in the trial record is recognised
            # as tried instead of being re-proposed forever.
            key = _spec_key(spec)
            if key in tried_keys:
                continue
            tried_keys.add(key)
            out.append(spec)
            continue
        family = rng.choices(pool, weights=[weights[f] for f in pool])[0]
        spec = {"family": family, "params": _params_for(family)}
        if strategy_class is not None:
            spec["strategy_class"] = strategy_class
        if _spec_key(spec) in tried_keys:
            continue
        tried_keys.add(_spec_key(spec))
        out.append(spec)
    return out
