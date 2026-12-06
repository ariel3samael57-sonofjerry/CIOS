"""
paper_drawdown.py
-----------------
Utility helpers for analysing a paper‑trade journal. The module is deliberately
lightweight and has no external dependencies – it works with plain Python
data structures that can be produced from CSV, JSON or any other storage format
used by the rest of the Krakenbot code base.

Public helpers:

* ``max_drawdown(equity_series)`` – Returns the maximum drawdown expressed as a
  decimal fraction (e.g. 0.12 for a 12 % drawdown). ``equity_series`` should be an
  ordered iterable of portfolio equity values (float or int) sampled over time.

* ``max_adverse_excursion(trades)`` – Returns the worst adverse excursion across
  a collection of trades. Each trade is represented as a mapping with the keys
  ``'side'`` (``'long'`` or ``'short'``), ``'entry_price'``, ``'high_price'`` and
  ``'low_price'``. The function computes the price move against the position
  from entry to the most unfavorable intra‑trade price and returns the maximum
  absolute price difference observed.

* ``DrawdownCircuitBreaker`` - paper-only breaker that halts new paper
  entries when equity falls a set fraction below its running peak, or
  loses a set fraction within one trading day, and re-arms only after a
  cooldown *and* a partial recovery. It reads equity numbers only; it never
  places, cancels or routes orders and never touches keys or the live switch.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence

__all__: Sequence[str] = ("DrawdownCircuitBreaker", "max_adverse_excursion", "max_drawdown")


def max_drawdown(equity_series: Iterable[float]) -> float:
    """
    Compute the maximum drawdown of a portfolio equity curve.

    Parameters
    ----------
    equity_series: Iterable[float]
        Ordered equity values (e.g. closing equity after each trade or time step).

    Returns
    -------
    float
        Maximum drawdown as a decimal fraction of the peak equity.
        Returns 0.0 for empty or monotonically increasing series.
    """
    peak = -float("inf")
    max_dd = 0.0
    for equity in equity_series:
        if equity > peak:
            peak = equity
        else:
            # drawdown relative to the peak seen so far
            dd = (peak - equity) / peak if peak != 0 else 0.0
            max_dd = max(max_dd, dd)
    return max_dd


def max_adverse_excursion(trades: Sequence[Mapping[str, float | str]]) -> float:
    """
    Compute the worst adverse excursion (MAE) across a list of trades.

    Each trade mapping must contain:
        - ``'side'``: ``'long'`` or ``'short'`` (case‑insensitive)
        - ``'entry_price'``: price at which the trade was entered
        - ``'high_price'``: highest price observed while the trade was open
        - ``'low_price'``: lowest price observed while the trade was open

    For a long trade the adverse move is ``entry_price - low_price``.
    For a short trade it is ``high_price - entry_price``.
    The function returns the maximum absolute adverse move across all trades.
    """
    max_ae = 0.0
    for trade in trades:
        side = str(trade.get("side", "")).lower()
        entry = float(trade.get("entry_price", 0.0))
        high = float(trade.get("high_price", entry))
        low = float(trade.get("low_price", entry))

        if side == "long":
            ae = entry - low
        elif side == "short":
            ae = high - entry
        else:
            # Unknown side – skip this trade
            continue
        max_ae = max(max_ae, ae)
    return max_ae


class DrawdownCircuitBreaker:
    """Paper-only drawdown circuit breaker.

    Feed it equity samples in time order with ``update(ts, equity)``; ask
    ``allows_entry()`` before opening a new paper position.

    Trips when either:
      * drawdown from the running peak >= ``max_drawdown`` (fraction), or
      * loss since the first sample of the current UTC day >= ``max_daily_loss``.

    Once tripped it stays tripped until BOTH ``cooldown_s`` seconds have
    passed since the trip AND equity has recovered to at least
    ``trip_equity + rearm_recovery * (peak - trip_equity)``. On re-arm the
    peak is reset to the current equity so the next trip measures fresh
    drawdown. Existing positions are not touched; the breaker only gates
    new entries.
    """

    def __init__(self, max_drawdown: float = 0.10, max_daily_loss: float = 0.05,
                 cooldown_s: float = 3600.0, rearm_recovery: float = 0.5):
        if not 0.0 < max_drawdown < 1.0:
            raise ValueError("max_drawdown must be in (0, 1)")
        if not 0.0 < max_daily_loss < 1.0:
            raise ValueError("max_daily_loss must be in (0, 1)")
        if cooldown_s < 0:
            raise ValueError("cooldown_s must be >= 0")
        if not 0.0 <= rearm_recovery <= 1.0:
            raise ValueError("rearm_recovery must be in [0, 1]")
        self.max_drawdown = float(max_drawdown)
        self.max_daily_loss = float(max_daily_loss)
        self.cooldown_s = float(cooldown_s)
        self.rearm_recovery = float(rearm_recovery)
        self.peak = None
        self.day = None
        self.day_open = None
        self.tripped = False
        self.trip_ts = None
        self.trip_equity = None
        self.trip_peak = None
        self.reason = ""
        self.trips = 0
        self._last_ts = None

    def drawdown(self, equity: float) -> float:
        """Current drawdown fraction from the running peak."""
        if not self.peak or self.peak <= 0:
            return 0.0
        return max(0.0, (self.peak - equity) / self.peak)

    def update(self, ts: float, equity: float) -> bool:
        """Record one equity sample. Returns True while the breaker is tripped."""
        ts = float(ts)
        equity = float(equity)
        if not math.isfinite(equity):
            raise ValueError("equity must be finite")
        if self._last_ts is not None and ts < self._last_ts:
            raise ValueError("samples must be in time order")
        self._last_ts = ts

        day = int(ts // 86400)
        if day != self.day:
            self.day = day
            self.day_open = equity

        if self.tripped:
            self._maybe_rearm(ts, equity)
            return self.tripped

        if self.peak is None or equity > self.peak:
            self.peak = equity

        dd = self.drawdown(equity)
        daily = (self.day_open - equity) / self.day_open if self.day_open and self.day_open > 0 else 0.0
        if dd >= self.max_drawdown:
            self._trip(ts, equity, f"drawdown {dd * 100:.2f}% >= {self.max_drawdown * 100:.2f}%")
        elif daily >= self.max_daily_loss:
            self._trip(ts, equity, f"daily loss {daily * 100:.2f}% >= {self.max_daily_loss * 100:.2f}%")
        return self.tripped

    def allows_entry(self) -> bool:
        return not self.tripped

    def _trip(self, ts: float, equity: float, reason: str) -> None:
        self.tripped = True
        self.trip_ts = ts
        self.trip_equity = equity
        self.trip_peak = self.peak
        self.reason = reason
        self.trips += 1

    def _maybe_rearm(self, ts: float, equity: float) -> None:
        if ts - self.trip_ts < self.cooldown_s:
            return
        target = self.trip_equity + self.rearm_recovery * (self.trip_peak - self.trip_equity)
        if equity >= target:
            self.tripped = False
            self.reason = ""
            self.peak = equity
            self.day_open = equity
