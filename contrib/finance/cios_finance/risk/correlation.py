"""Rolling correlation matrix for multi-asset paper portfolios (queue #681).

``correlation_ok`` in ``sizing.py`` is a single-symbol gate; this module
computes the whole matrix so a paper portfolio can be judged for
diversification: BTC/ETH/USDT (or any) positions whose returns move
together are one bet, not three. Pure pandas/numpy, no network.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def correlation_matrix(returns: pd.DataFrame, window: int | None = None,
                       min_periods: int = 2) -> pd.DataFrame:
    """Pearson correlation matrix of per-symbol returns.

    ``window`` restricts the matrix to the last ``window`` rows (a
    rolling window's latest value); ``None`` uses the full sample.
    Columns with fewer than ``min_periods`` observations, or with zero
    variance, yield NaN in their row/column.
    """
    if not isinstance(returns, pd.DataFrame):
        raise TypeError("returns must be a pandas DataFrame")
    if returns.empty:
        return pd.DataFrame(index=returns.columns, columns=returns.columns, dtype=float)
    frame = returns.iloc[-window:] if window is not None else returns
    if window is not None and window < 1:
        raise ValueError("window must be positive")
    return frame.corr(min_periods=min_periods)


def rolling_correlation(returns: pd.DataFrame, window: int) -> dict:
    """Rolling pairwise correlations over ``window`` rows.

    Returns ``{(a, b): Series}`` for each unordered pair, the Series
    indexed like ``returns``. A pair's Series is NaN until ``window``
    observations exist.
    """
    if window < 2:
        raise ValueError("window must be at least 2")
    out = {}
    cols = list(returns.columns)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            out[(a, b)] = returns[a].rolling(window).corr(returns[b])
    return out


def _off_diagonal(matrix: pd.DataFrame) -> np.ndarray:
    values = matrix.to_numpy(dtype=float)
    n = values.shape[0]
    mask = ~np.eye(n, dtype=bool)
    return values[mask]


def mean_abs_correlation(matrix: pd.DataFrame) -> float:
    """Mean |correlation| over all off-diagonal pairs (0..1).

    0 means the book is uncorrelated; near 1 means every position moves
    together and diversification is an illusion.
    """
    vals = _off_diagonal(matrix)
    vals = vals[np.isfinite(vals)]
    if vals.size == 0:
        return 0.0
    return float(np.mean(np.abs(vals)))


def diversification_score(matrix: pd.DataFrame) -> float:
    """1 - mean |correlation|: higher means better diversified."""
    return 1.0 - mean_abs_correlation(matrix)


def max_pairwise_correlation(matrix: pd.DataFrame) -> tuple[str, str, float] | None:
    """The most correlated pair ``(a, b, corr)`` by absolute value, else None."""
    cols = list(matrix.columns)
    best = None
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            v = matrix.at[a, b]
            if v is None or (isinstance(v, float) and np.isnan(v)):
                continue
            if best is None or abs(v) > abs(best[2]):
                best = (a, b, float(v))
    return best


def highly_correlated_pairs(matrix: pd.DataFrame,
                            threshold: float = 0.80) -> list[tuple[str, str, float]]:
    """Pairs with |correlation| above ``threshold``, worst first."""
    cols = list(matrix.columns)
    out = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            v = matrix.at[a, b]
            if v is None or (isinstance(v, float) and np.isnan(v)):
                continue
            if abs(float(v)) > threshold:
                out.append((a, b, float(v)))
    out.sort(key=lambda item: -abs(item[2]))
    return out
