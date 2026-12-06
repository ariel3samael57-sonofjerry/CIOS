"""ADX filter extension for the paper regime code (job #2582).

Paper only. Extends ``strategies.SignalConfluenceFilter`` (which takes a
ready-made ADX number) with:

* ``wilder_adx``: +DI, -DI and ADX computed from OHLC with Wilder smoothing,
  so callers no longer need an external ADX value.
* ``AdxRegimeFilter``: hysteresis on ADX (trend regime is entered at
  ``enter_adx`` and only left below ``exit_adx``), a rising-ADX option, and
  a directional check that a long needs +DI > -DI (short the reverse).
* ``AdxRegimeFilter.filter_signals``: runs the existing confluence rule and
  then applies the ADX regime + direction gate.

Missing history (warm-up) fails closed: no entry is allowed.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from krakenbot.strategies import Signal, SignalConfluenceFilter

__all__ = ["AdxRegimeFilter", "AdxState", "wilder_adx"]


def _f(xs: Sequence[float], name: str) -> list[float]:
    out = [float(x) for x in xs]
    if any(not math.isfinite(x) for x in out):
        raise ValueError(f"{name} must be finite")
    return out


def wilder_adx(highs, lows, closes, period: int = 14):
    """Return (plus_di, minus_di, adx) lists aligned with the input.

    DI values start at index ``period``; ADX starts at ``2 * period - 1``.
    Earlier entries are ``None``.
    """
    if period < 2:
        raise ValueError("period must be >= 2")
    h, lo, c = _f(highs, "highs"), _f(lows, "lows"), _f(closes, "closes")
    n = len(c)
    if not len(h) == len(lo) == n:
        raise ValueError("highs, lows and closes must have equal length")
    pdi: list[float | None] = [None] * n
    mdi: list[float | None] = [None] * n
    adx: list[float | None] = [None] * n
    if n <= period:
        return pdi, mdi, adx
    tr, pdm, mdm = [], [], []
    for i in range(1, n):
        up = h[i] - h[i - 1]
        dn = lo[i - 1] - lo[i]
        pdm.append(up if up > dn and up > 0 else 0.0)
        mdm.append(dn if dn > up and dn > 0 else 0.0)
        tr.append(max(h[i] - lo[i], abs(h[i] - c[i - 1]), abs(lo[i] - c[i - 1])))
    s_tr, s_p, s_m = sum(tr[:period]), sum(pdm[:period]), sum(mdm[:period])
    dx: list[float] = []
    for j in range(period - 1, len(tr)):
        if j > period - 1:
            s_tr = s_tr - s_tr / period + tr[j]
            s_p = s_p - s_p / period + pdm[j]
            s_m = s_m - s_m / period + mdm[j]
        i = j + 1
        p = 100.0 * s_p / s_tr if s_tr > 0 else 0.0
        m = 100.0 * s_m / s_tr if s_tr > 0 else 0.0
        pdi[i], mdi[i] = p, m
        dx.append(100.0 * abs(p - m) / (p + m) if p + m > 0 else 0.0)
        if len(dx) == period:
            adx[i] = sum(dx) / period
        elif len(dx) > period:
            adx[i] = (adx[i - 1] * (period - 1) + dx[-1]) / period
    return pdi, mdi, adx


@dataclass(frozen=True)
class AdxState:
    adx: float | None
    plus_di: float | None
    minus_di: float | None
    trending: bool
    rising: bool


class AdxRegimeFilter(SignalConfluenceFilter):
    """Confluence filter with a computed, hysteretic ADX regime gate."""

    def __init__(
        self,
        min_signals: int = 2,
        enter_adx: float = 25.0,
        exit_adx: float = 20.0,
        period: int = 14,
        require_rising: bool = False,
        rising_lookback: int = 3,
        require_di_agreement: bool = True,
    ) -> None:
        if exit_adx > enter_adx:
            raise ValueError("exit_adx must be <= enter_adx")
        if rising_lookback < 1:
            raise ValueError("rising_lookback must be >= 1")
        super().__init__(min_signals=min_signals, min_adx=exit_adx)
        self.enter_adx = enter_adx
        self.exit_adx = exit_adx
        self.period = period
        self.require_rising = require_rising
        self.rising_lookback = rising_lookback
        self.require_di_agreement = require_di_agreement

    def regime_series(self, highs, lows, closes) -> list[AdxState]:
        pdi, mdi, adx = wilder_adx(highs, lows, closes, self.period)
        out: list[AdxState] = []
        trending = False
        for i, a in enumerate(adx):
            if a is None:
                trending = False
            elif trending:
                trending = a >= self.exit_adx
            else:
                trending = a >= self.enter_adx
            back = i - self.rising_lookback
            rising = (
                a is not None
                and back >= 0
                and adx[back] is not None
                and a > adx[back]
            )
            out.append(AdxState(a, pdi[i], mdi[i], trending, rising))
        return out

    def allows(self, state: AdxState, direction: int) -> bool:
        if state.adx is None or not state.trending:
            return False
        if self.require_rising and not state.rising:
            return False
        if self.require_di_agreement and direction != 0:
            if state.plus_di is None or state.minus_di is None:
                return False
            if direction > 0 and not state.plus_di > state.minus_di:
                return False
            if direction < 0 and not state.minus_di > state.plus_di:
                return False
        return True

    def filter_with_ohlc(self, signals: list[Signal], highs, lows, closes) -> int | None:
        """Entry direction for the last bar, or None when blocked."""
        states = self.regime_series(highs, lows, closes)
        if not states:
            return None
        st = states[-1]
        if st.adx is None:
            return None
        direction = super().filter_signals(signals, max(st.adx, self.exit_adx))
        if direction is None:
            return None
        return direction if self.allows(st, direction) else None
