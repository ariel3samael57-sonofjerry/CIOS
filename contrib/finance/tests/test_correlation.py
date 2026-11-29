"""Rolling correlation matrix for multi-asset paper portfolios (#681)."""

import numpy as np
import pandas as pd
import pytest

from cios_finance.risk.correlation import (
    correlation_matrix,
    diversification_score,
    highly_correlated_pairs,
    max_pairwise_correlation,
    mean_abs_correlation,
    rolling_correlation,
)


def _returns():
    idx = pd.RangeIndex(10)
    a = pd.Series([0.01, -0.02, 0.03, 0.01, -0.01, 0.02, -0.03, 0.01, 0.02, -0.01])
    return pd.DataFrame(
        {
            "BTC": a,
            "ETH": a * 2.0,  # perfectly correlated with BTC
            "USDT": -a,  # perfectly anti-correlated with BTC
            "SOL": pd.Series([0.02, 0.01, -0.01, 0.03, 0.02, -0.02, 0.01, -0.01, 0.03, 0.02]),
        },
        index=idx,
    )


def test_correlation_matrix_known_values():
    m = correlation_matrix(_returns())
    assert m.at["BTC", "ETH"] == pytest.approx(1.0)
    assert m.at["BTC", "USDT"] == pytest.approx(-1.0)
    assert m.at["BTC", "BTC"] == pytest.approx(1.0)
    assert abs(m.at["BTC", "SOL"]) < 0.9


def test_correlation_matrix_window_uses_last_rows():
    df = _returns()
    m = correlation_matrix(df, window=4)
    assert m.at["BTC", "ETH"] == pytest.approx(1.0)
    assert m.shape == (4, 4)
    with pytest.raises(ValueError):
        correlation_matrix(df, window=0)


def test_correlation_matrix_empty_and_bad_input():
    empty = pd.DataFrame(columns=["BTC", "ETH"])
    m = correlation_matrix(empty)
    assert m.shape == (2, 2) and bool(m.isna().all().all())
    with pytest.raises(TypeError):
        correlation_matrix([[1, 2], [3, 4]])


def test_rolling_correlation_pairs():
    rolled = rolling_correlation(_returns(), window=4)
    assert set(rolled) == {("BTC", "ETH"), ("BTC", "USDT"), ("BTC", "SOL"),
                           ("ETH", "USDT"), ("ETH", "SOL"), ("USDT", "SOL")}
    assert rolled[("BTC", "ETH")].iloc[:3].isna().all()
    assert rolled[("BTC", "ETH")].iloc[-1] == pytest.approx(1.0)
    assert rolled[("BTC", "USDT")].iloc[-1] == pytest.approx(-1.0)
    with pytest.raises(ValueError):
        rolling_correlation(_returns(), window=1)


def test_diversification_helpers():
    m = correlation_matrix(_returns())
    assert mean_abs_correlation(m) == pytest.approx(float(np.mean(np.abs(
        [1.0, 1.0, m.at["BTC", "SOL"], 1.0, m.at["ETH", "SOL"], m.at["USDT", "SOL"]]))))
    assert diversification_score(m) == pytest.approx(1.0 - mean_abs_correlation(m))
    assert max_pairwise_correlation(m) in (("BTC", "ETH", 1.0), ("BTC", "USDT", -1.0),
                                           ("ETH", "USDT", -1.0))
    hot = highly_correlated_pairs(m, threshold=0.8)
    assert ("BTC", "ETH", 1.0) in hot and ("BTC", "USDT", -1.0) in hot
    assert highly_correlated_pairs(m, threshold=1.0) == []


def test_single_symbol_matrix_scores_zero():
    m = correlation_matrix(pd.DataFrame({"BTC": [0.01, -0.02, 0.03]}))
    assert mean_abs_correlation(m) == 0.0
    assert diversification_score(m) == 1.0
    assert max_pairwise_correlation(m) is None
