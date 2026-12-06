"""Bollinger Band squeeze detector for the paper pipeline (job #2576).

Paper only: pure functions over OHLC lists, no orders, no network.

A *squeeze* is a low-volatility regime where the Bollinger Bands contract.
Two standard definitions are supported and can be combined:

* ``bandwidth``: BB bandwidth ``(upper - lower) / middle`` is at or below the
  ``pct``-th percentile of its own trailing ``lookback`` values. Once a
  bandwidth squeeze starts, that threshold is frozen and the squeeze holds
  while bandwidth stays within ``release_tol`` of it; otherwise a long quiet
  spell would drag the trailing percentile down and end the squeeze early.
* ``keltner``: the Bollinger Bands sit inside the Keltner Channel
  (EMA +/- ``kc_mult`` * ATR), the "TTM squeeze" rule.

A *release* (``fire``) is the first bar after a squeeze ends; its direction
is the sign of ``close - middle`` on that bar (+1 up, -1 down).

All series are aligned with the input; values that need more history than
is available are ``None`` (and the squeeze flag is ``False``), so nothing
is ever inferred from incomplete windows.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

__all__ = [
    "SqueezeBar",
    "SqueezeConfig",
    "atr",
    "bollinger",
    "detect_squeeze",
    "ema",
    "keltner",
]


@dataclass(frozen=True)
class SqueezeConfig:
    period: int = 20
    num_std: float = 2.0
    kc_period: int = 20
    kc_mult: float = 1.5
    lookback: int = 120
    pct: float = 0.10
    mode: str = "both"  # "bandwidth", "keltner", "both" (AND) or "either" (OR)
    release_tol: float = 0.25  # bandwidth squeeze holds while bw <= q0 * (1 + tol)

    def __post_init__(self) -> None:
        if self.period < 2 or self.kc_period < 1 or self.lookback < 2:
            raise ValueError("period >= 2, kc_period >= 1, lookback >= 2 required")
        if self.num_std <= 0 or self.kc_mult <= 0:
            raise ValueError("num_std and kc_mult must be > 0")
        if self.release_tol < 0:
            raise ValueError("release_tol must be >= 0")
        if not 0.0 < self.pct < 1.0:
            raise ValueError("pct must be in (0, 1)")
        if self.mode not in ("bandwidth", "keltner", "both", "either"):
            raise ValueError("mode must be bandwidth, keltner, both or either")


@dataclass(frozen=True)
class SqueezeBar:
    index: int
    middle: float | None
    upper: float | None
    lower: float | None
    bandwidth: float | None
    kc_upper: float | None
    kc_lower: float | None
    squeeze: bool
    fire: int  # 0 none, +1 upward release, -1 downward release


def _check(xs: Sequence[float], name: str) -> list[float]:
    out = [float(x) for x in xs]
    if any(not math.isfinite(x) for x in out):
        raise ValueError(f"{name} must be finite")
    return out


def bollinger(closes: Sequence[float], period: int = 20, num_std: float = 2.0):
    """Return (middle, upper, lower) lists; population stdev, None until warm."""
    c = _check(closes, "closes")
    mid: list[float | None] = [None] * len(c)
    up: list[float | None] = [None] * len(c)
    lo: list[float | None] = [None] * len(c)
    for i in range(period - 1, len(c)):
        w = c[i - period + 1 : i + 1]
        m = sum(w) / period
        sd = math.sqrt(sum((x - m) ** 2 for x in w) / period)
        mid[i], up[i], lo[i] = m, m + num_std * sd, m - num_std * sd
    return mid, up, lo


def ema(xs: Sequence[float], period: int) -> list[float | None]:
    """EMA seeded with the SMA of the first ``period`` values."""
    v = _check(xs, "values")
    out: list[float | None] = [None] * len(v)
    if len(v) < period:
        return out
    k = 2.0 / (period + 1)
    cur = sum(v[:period]) / period
    out[period - 1] = cur
    for i in range(period, len(v)):
        cur = v[i] * k + cur * (1 - k)
        out[i] = cur
    return out


def atr(highs, lows, closes, period: int = 20) -> list[float | None]:
    """Wilder ATR (true range, RMA seeded with the mean of the first window)."""
    h, lo_, c = _check(highs, "highs"), _check(lows, "lows"), _check(closes, "closes")
    if not len(h) == len(lo_) == len(c):
        raise ValueError("highs, lows and closes must have equal length")
    tr = []
    for i in range(len(c)):
        if i == 0:
            tr.append(h[i] - lo_[i])
        else:
            tr.append(max(h[i] - lo_[i], abs(h[i] - c[i - 1]), abs(lo_[i] - c[i - 1])))
    out: list[float | None] = [None] * len(c)
    if len(c) < period:
        return out
    cur = sum(tr[:period]) / period
    out[period - 1] = cur
    for i in range(period, len(c)):
        cur = (cur * (period - 1) + tr[i]) / period
        out[i] = cur
    return out


def keltner(highs, lows, closes, period: int = 20, mult: float = 1.5):
    """Return (kc_upper, kc_lower): EMA(close) +/- mult * ATR."""
    mid = ema(closes, period)
    a = atr(highs, lows, closes, period)
    up: list[float | None] = []
    lo: list[float | None] = []
    for m, r in zip(mid, a, strict=True):
        if m is None or r is None:
            up.append(None)
            lo.append(None)
        else:
            up.append(m + mult * r)
            lo.append(m - mult * r)
    return up, lo


def _percentile(window: list[float], pct: float) -> float:
    """Linear-interpolated pct-th percentile of window."""
    s = sorted(window)
    pos = pct * (len(s) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def detect_squeeze(highs, lows, closes, cfg: SqueezeConfig | None = None) -> list[SqueezeBar]:
    """Per-bar squeeze state and release signals."""
    cfg = cfg or SqueezeConfig()
    c = _check(closes, "closes")
    mid, up, lo = bollinger(c, cfg.period, cfg.num_std)
    kcu, kcl = keltner(highs, lows, c, cfg.kc_period, cfg.kc_mult)
    bw: list[float | None] = [
        (u - low) / m if m not in (None, 0) and u is not None and low is not None else None
        for m, u, low in zip(mid, up, lo, strict=True)
    ]
    bars: list[SqueezeBar] = []
    prev_sq = False
    frozen: float | None = None  # bandwidth threshold of the running squeeze
    for i in range(len(c)):
        bw_sq = False
        if bw[i] is not None:
            hist = [x for x in bw[max(0, i - cfg.lookback + 1) : i + 1] if x is not None]
            if len(hist) >= cfg.lookback:
                if frozen is not None and bw[i] <= frozen * (1 + cfg.release_tol):
                    bw_sq = True
                else:
                    q = _percentile(hist, cfg.pct)
                    bw_sq = bw[i] <= q
                    frozen = q if bw_sq else None
        if not bw_sq:
            frozen = None
        kc_sq = (
            up[i] is not None
            and kcu[i] is not None
            and up[i] < kcu[i]
            and lo[i] > kcl[i]
        )
        sq = {
            "bandwidth": bw_sq,
            "keltner": kc_sq,
            "both": bw_sq and kc_sq,
            "either": bw_sq or kc_sq,
        }[cfg.mode]
        fire = 0
        if prev_sq and not sq and mid[i] is not None:
            fire = 1 if c[i] > mid[i] else -1 if c[i] < mid[i] else 0
        bars.append(SqueezeBar(i, mid[i], up[i], lo[i], bw[i], kcu[i], kcl[i], sq, fire))
        prev_sq = sq
    return bars
