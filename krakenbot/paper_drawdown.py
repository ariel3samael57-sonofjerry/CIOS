"""
paper_drawdown.py
-----------------
Utility helpers for analysing a paper‑trade journal. The module is deliberately
lightweight and has no external dependencies – it works with plain Python
data structures that can be produced from CSV, JSON or any other storage format
used by the rest of the Krakenbot code base.

Two public functions are provided:

* ``max_drawdown(equity_series)`` – Returns the maximum drawdown expressed as a
  decimal fraction (e.g. 0.12 for a 12 % drawdown). ``equity_series`` should be an
  ordered iterable of portfolio equity values (float or int) sampled over time.

* ``max_adverse_excursion(trades)`` – Returns the worst adverse excursion across
  a collection of trades. Each trade is represented as a mapping with the keys
  ``'side'`` (``'long'`` or ``'short'``), ``'entry_price'``, ``'high_price'`` and
  ``'low_price'``. The function computes the price move against the position
  from entry to the most unfavorable intra‑trade price and returns the maximum
  absolute price difference observed.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Sequence

__all__: Sequence[str] = ("max_drawdown", "max_adverse_excursion")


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
            if dd > max_dd:
                max_dd = dd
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
        if ae > max_ae:
            max_ae = ae
    return max_ae
```
