"""Risk-adjusted metrics for paper evolve candidates (job #2733).

PAPER ONLY. Pure functions over an equity curve or a return series; no
network, keys or order paths.

* ``max_drawdown``  largest peak-to-trough fall, as a positive fraction
* ``cagr``          compound annual growth rate from an equity curve
* ``calmar_ratio``  ``cagr / max_drawdown``
* ``omega_ratio``   ``sum(max(r - t, 0)) / sum(max(t - r, 0))`` for a
  per-period threshold ``t`` (default 0)

Edge cases are fixed so a fitness function never sees NaN:

* no drawdown: Calmar is ``inf`` when CAGR > 0, else ``0.0``
* no returns below the threshold: Omega is ``inf`` when some return is
  above it, else ``1.0`` (every return equals the threshold)
"""

from __future__ import annotations

import math
from collections.abc import Sequence

HOURS_PER_YEAR = 24 * 365


def _check_equity(equity: Sequence[float]) -> None:
    if len(equity) < 2:
        raise ValueError("need at least 2 equity points")
    for v in equity:
        if not v > 0 or math.isinf(v):
            raise ValueError("equity values must be positive finite numbers")


def returns_from_equity(equity: Sequence[float]) -> list[float]:
    """Simple per-period returns ``e[i] / e[i-1] - 1``."""
    _check_equity(equity)
    return [equity[i] / equity[i - 1] - 1.0 for i in range(1, len(equity))]


def max_drawdown(equity: Sequence[float]) -> float:
    """Largest fall from a running peak, e.g. 0.25 for a 25 % drawdown."""
    _check_equity(equity)
    peak = equity[0]
    worst = 0.0
    for v in equity:
        peak = max(peak, v)
        worst = max(worst, 1.0 - v / peak)
    return worst


def cagr(equity: Sequence[float], periods_per_year: float = HOURS_PER_YEAR) -> float:
    """Annualised growth; ``len(equity) - 1`` periods elapse."""
    _check_equity(equity)
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be > 0")
    years = (len(equity) - 1) / periods_per_year
    return (equity[-1] / equity[0]) ** (1.0 / years) - 1.0


def calmar_ratio(equity: Sequence[float], periods_per_year: float = HOURS_PER_YEAR) -> float:
    growth = cagr(equity, periods_per_year)
    dd = max_drawdown(equity)
    if dd <= 1e-15:
        return math.inf if growth > 0 else 0.0
    return growth / dd


def omega_ratio(returns: Sequence[float], threshold: float = 0.0) -> float:
    if not returns:
        raise ValueError("need at least 1 return")
    gain = math.fsum(max(r - threshold, 0.0) for r in returns)
    loss = math.fsum(max(threshold - r, 0.0) for r in returns)
    if loss <= 1e-15:
        return math.inf if gain > 1e-15 else 1.0
    return gain / loss


def summary(equity: Sequence[float], periods_per_year: float = HOURS_PER_YEAR,
            omega_threshold: float = 0.0) -> dict[str, float]:
    """All metrics for one candidate, keyed for the evolve results table."""
    return {
        "max_drawdown": max_drawdown(equity),
        "cagr": cagr(equity, periods_per_year),
        "calmar": calmar_ratio(equity, periods_per_year),
        "omega": omega_ratio(returns_from_equity(equity), omega_threshold),
    }
