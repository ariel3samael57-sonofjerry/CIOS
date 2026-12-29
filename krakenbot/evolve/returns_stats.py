"""Utility functions for basic return statistics.

The module provides pure-Python implementations of common financial metrics
without any third-party dependencies. All functions raise ``ValueError`` when
called with an empty sequence.
"""

from __future__ import annotations

import math
from typing import Iterable, List, Tuple

__all__: List[str] = [
    "mean_return",
    "vol",
    "sharpe",
    "win_rate",
    "best_worst",
]


def _validate_non_empty(values: Iterable[float]) -> List[float]:
    """Convert *values* to a list and ensure it is not empty.

    Raises:
        ValueError: If the resulting list is empty.
    """
    lst = list(values)
    if not lst:
        raise ValueError("returns sequence must not be empty")
    return lst


def mean_return(returns: Iterable[float]) -> float:
    """Return the arithmetic mean of *returns*.

    Raises ``ValueError`` for an empty input.
    """
    data = _validate_non_empty(returns)
    return sum(data) / len(data)


def vol(returns: Iterable[float]) -> float:
    """Population standard deviation of *returns*.

    Returns ``0.0`` when all values are identical. Raises ``ValueError`` for an
    empty input.
    """
    data = _validate_non_empty(returns)
    m = mean_return(data)
    variance = sum((x - m) ** 2 for x in data) / len(data)
    return math.sqrt(variance)


def sharpe(returns: Iterable[float]) -> float:
    """Sharpe ratio defined as ``mean / vol``.

    If the volatility is zero the function returns ``0.0`` to avoid division
    by zero. ``ValueError`` is raised for an empty input.
    """
    data = _validate_non_empty(returns)
    v = vol(data)
    if v == 0.0:
        return 0.0
    return mean_return(data) / v


def win_rate(returns: Iterable[float]) -> float:
    """Fraction of positive returns.

    Raises ``ValueError`` for an empty input.
    """
    data = _validate_non_empty(returns)
    wins = sum(1 for x in data if x > 0)
    return wins / len(data)


def best_worst(returns: Iterable[float]) -> Tuple[float, float]:
    """Return a tuple ``(max_return, min_return)``.

    Raises ``ValueError`` for an empty input.
    """
    data = _validate_non_empty(returns)
    return max(data), min(data)


if __name__ == "__main__":
    TOL = 1e-9

    def approx_eq(a: float, b: float) -> bool:
        return abs(a - b) <= TOL

    # Vector test cases
    assert approx_eq(mean_return([0.01, -0.02, 0.03]), 0.006666666666666667)
    assert approx_eq(win_rate([0.01, -0.02, 0.03]), 0.6666666666666666)
    assert best_worst([0.01, -0.02, 0.03]) == (0.03, -0.02)
    assert approx_eq(sharpe([0.02, 0.02]), 0.0)
    assert approx_eq(vol([0.02, 0.02]), 0.0)

    print("PASS")
