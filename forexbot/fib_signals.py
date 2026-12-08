"""Forex Fibonacci signal family (job #3958). PAPER ONLY.

Pure functions over OHLC series: no network, no keys, no order paths, and
nothing here is wired into the live paper loop or strategy.json.

Contents
--------
* ``find_swings``          confirmed fractal swing highs/lows (no look-ahead:
                           a swing at bar i is only known at bar i + right)
* ``retracement_levels``   23.6 / 38.2 / 50 / 61.8 / 78.6 % of a leg
* ``extension_levels``     127.2 / 161.8 / 261.8 % of a leg
* ``fib_pivots``           Fibonacci floor pivots from the prior period H/L/C
* ``confirmation``         bullish/bearish pin bar or engulfing candle
* ``confluence_score``     0..4: Fib level + swing structure + candle
                           confirmation + round number
* ``generate_signals``     retracement-entry signals with stop and target

A leg is the move between the two most recent confirmed swings. In an up
leg (swing low then swing high) a long setup is a bar whose low trades into
the 38.2-61.8 % retracement zone and closes back above the 61.8 % level with
bullish confirmation. Stop: beyond the 78.6 % level. Target: the 127.2 %
extension of the leg. Down legs are the mirror image.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

RETRACEMENTS = (0.236, 0.382, 0.5, 0.618, 0.786)
EXTENSIONS = (1.272, 1.618, 2.618)


@dataclass(frozen=True)
class Swing:
    index: int      # bar of the extreme
    known_at: int   # first bar at which the swing is confirmed
    price: float
    kind: str       # "high" or "low"


@dataclass(frozen=True)
class Signal:
    index: int      # bar whose close triggers the entry
    side: int       # +1 long, -1 short
    entry: float
    stop: float
    target: float
    score: int      # confluence score 0..4
    leg_start: float
    leg_end: float


def _check_ohlc(o, h, lo, c) -> int:
    n = len(c)
    if not (len(o) == len(h) == len(lo) == n):
        raise ValueError("open/high/low/close must have equal length")
    for i in range(n):
        if h[i] < lo[i]:
            raise ValueError(f"high < low at bar {i}")
    return n


def _merge_same_kind(out: list[Swing], s: Swing) -> None:
    """Append ``s`` keeping highs and lows alternating (more extreme wins)."""
    if out and out[-1].kind == s.kind:
        better = (s.price > out[-1].price) if s.kind == "high" else (s.price < out[-1].price)
        if better:
            out[-1] = s
        return
    out.append(s)


def find_swings(highs: Sequence[float], lows: Sequence[float], left: int = 3,
                right: int = 3, merge: bool = True) -> list[Swing]:
    """Fractal swings: a bar whose high (low) is strictly the max (min) of
    ``left`` bars before and ``right`` bars after. Consecutive swings of the
    same kind keep only the more extreme one, so highs and lows alternate
    (``merge=True``). Merging looks at later swings, so a bar-by-bar consumer
    must use ``merge=False`` and merge as swings become known."""
    if left < 1 or right < 1:
        raise ValueError("left and right must be >= 1")
    if len(highs) != len(lows):
        raise ValueError("highs and lows must have equal length")
    raw: list[Swing] = []
    for i in range(left, len(highs) - right):
        win_h = list(highs[i - left:i]) + list(highs[i + 1:i + right + 1])
        win_l = list(lows[i - left:i]) + list(lows[i + 1:i + right + 1])
        is_high = highs[i] > max(win_h)
        is_low = lows[i] < min(win_l)
        if is_high:
            raw.append(Swing(i, i + right, highs[i], "high"))
        if is_low:
            raw.append(Swing(i, i + right, lows[i], "low"))
    if not merge:
        return raw
    out: list[Swing] = []
    for s in raw:
        _merge_same_kind(out, s)
    return out


def retracement_levels(start: float, end: float) -> dict[float, float]:
    """Price at each retracement ratio of the leg start -> end."""
    span = end - start
    return {r: end - r * span for r in RETRACEMENTS}


def extension_levels(start: float, end: float) -> dict[float, float]:
    """Price at each extension ratio of the leg start -> end, beyond ``end``."""
    span = end - start
    return {r: start + r * span for r in EXTENSIONS}


def fib_pivots(high: float, low: float, close: float) -> dict[str, float]:
    """Fibonacci floor pivots from the previous period's high, low, close."""
    if high < low:
        raise ValueError("high must be >= low")
    p = (high + low + close) / 3.0
    rng = high - low
    return {
        "P": p,
        "R1": p + 0.382 * rng, "R2": p + 0.618 * rng, "R3": p + 1.0 * rng,
        "S1": p - 0.382 * rng, "S2": p - 0.618 * rng, "S3": p - 1.0 * rng,
    }


def confirmation(o: float, h: float, lo: float, c: float, prev_o: float,
                 prev_c: float) -> int:
    """+1 bullish, -1 bearish, 0 none.

    Bullish pin bar: lower wick >= 2x body and >= 60 % of the range, close in
    the upper third. Bullish engulfing: previous bar down, this bar up, body
    covers the previous body. Bearish rules mirror these."""
    rng = h - lo
    if rng <= 0:
        return 0
    body = abs(c - o)
    lower = min(o, c) - lo
    upper = h - max(o, c)
    if lower >= 2 * body and lower >= 0.6 * rng and c >= lo + 2 * rng / 3:
        return 1
    if upper >= 2 * body and upper >= 0.6 * rng and c <= lo + rng / 3:
        return -1
    if prev_c < prev_o and c > o and c >= prev_o and o <= prev_c:
        return 1
    if prev_c > prev_o and c < o and c <= prev_o and o >= prev_c:
        return -1
    return 0


def near_round_number(price: float, pip: float, step_pips: int = 50,
                      tol_pips: float = 5.0) -> bool:
    """True when price is within ``tol_pips`` of a multiple of ``step_pips``."""
    if pip <= 0 or step_pips <= 0:
        raise ValueError("pip and step_pips must be > 0")
    step = step_pips * pip
    nearest = round(price / step) * step
    return abs(price - nearest) <= tol_pips * pip + 1e-12


def confluence_score(level_hit: bool, structure_ok: bool, confirm: bool,
                     round_number: bool) -> int:
    return int(level_hit) + int(structure_ok) + int(confirm) + int(round_number)


def generate_signals(o: Sequence[float], h: Sequence[float], lo: Sequence[float],
                     c: Sequence[float], pip: float, left: int = 3, right: int = 3,
                     min_leg_pips: float = 30.0, min_score: int = 3) -> list[Signal]:
    """Retracement-entry signals using only information known at each bar."""
    n = _check_ohlc(o, h, lo, c)
    raw = find_swings(h, lo, left, right, merge=False)
    out: list[Signal] = []
    swings: list[Swing] = []   # merged as each swing becomes known: no look-ahead
    r = 0
    used_leg = None     # one signal per leg
    for i in range(1, n):
        while r < len(raw) and raw[r].known_at <= i - 1:
            _merge_same_kind(swings, raw[r])
            r += 1
        k = len(swings)
        if k < 2:
            continue
        a, b = swings[k - 2], swings[k - 1]
        if (b.price - a.price) == 0 or abs(b.price - a.price) < min_leg_pips * pip:
            continue
        if used_leg == (a.index, b.index) or i <= b.index:
            continue
        side = 1 if b.kind == "high" else -1
        ret = retracement_levels(a.price, b.price)
        ext = extension_levels(a.price, b.price)
        z_near, z_far, stop_lvl = ret[0.382], ret[0.618], ret[0.786]
        # The leg is void once price goes beyond its start or past the stop.
        if side == 1:
            if lo[i] <= stop_lvl:
                used_leg = (a.index, b.index)
                continue
            level_hit = lo[i] <= z_near
            closes_back = z_far < c[i] < b.price
        else:
            if h[i] >= stop_lvl:
                used_leg = (a.index, b.index)
                continue
            level_hit = h[i] >= z_near
            closes_back = b.price < c[i] < z_far
        if not (level_hit and closes_back):
            continue
        conf = confirmation(o[i], h[i], lo[i], c[i], o[i - 1], c[i - 1]) == side
        # Structure: swings alternate, so swings[k - 3] is the previous swing
        # of the same kind as the leg end. A trend leg breaks it.
        structure_ok = k >= 3 and (
            b.price > swings[k - 3].price if side == 1 else b.price < swings[k - 3].price
        )
        touch = lo[i] if side == 1 else h[i]
        rn = near_round_number(touch, pip)
        score = confluence_score(True, structure_ok, conf, rn)
        if score < min_score:
            continue
        stop = stop_lvl - side * 2 * pip
        out.append(Signal(i, side, c[i], stop, ext[1.272], score, a.price, b.price))
        used_leg = (a.index, b.index)
    return out
