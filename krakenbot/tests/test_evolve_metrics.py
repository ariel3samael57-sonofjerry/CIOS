"""Tests for krakenbot/evolve/metrics.py (job #2733, paper only)."""

import math

import pytest

from krakenbot.evolve.metrics import (
    cagr,
    calmar_ratio,
    max_drawdown,
    omega_ratio,
    returns_from_equity,
    summary,
)


def test_max_drawdown_hand_example():
    # Peak 120, trough 90 -> 25 %; later peak 130 then 117 -> 10 %.
    assert max_drawdown([100, 120, 90, 130, 117]) == pytest.approx(0.25)
    assert max_drawdown([100, 101, 102]) == 0.0


def test_cagr_one_year_of_daily_points():
    eq = [100.0] * 365 + [121.0]  # 365 periods elapse
    assert cagr(eq, 365) == pytest.approx(0.21)
    # Two years to double -> sqrt(2) - 1 per year.
    assert cagr([1.0, 2.0], 0.5) == pytest.approx(math.sqrt(2) - 1)


def test_calmar():
    eq = [100.0, 80.0] + [100.0] * 363 + [110.0]
    assert calmar_ratio(eq, 365) == pytest.approx(0.10 / 0.20)
    assert calmar_ratio([100.0, 110.0], 1) == math.inf
    assert calmar_ratio([100.0, 100.0], 1) == 0.0


def test_omega_hand_example():
    r = [0.02, -0.01, 0.03, -0.02]
    assert omega_ratio(r) == pytest.approx(0.05 / 0.03)
    # Threshold 0.01: gains 0.01 + 0.02, losses 0.02 + 0.03.
    assert omega_ratio(r, 0.01) == pytest.approx(0.03 / 0.05)
    assert omega_ratio([0.01, 0.0]) == math.inf
    assert omega_ratio([0.0, 0.0]) == 1.0


def test_returns_and_summary():
    eq = [100.0, 110.0, 99.0]
    assert returns_from_equity(eq) == pytest.approx([0.1, -0.1])
    s = summary(eq, periods_per_year=2)
    assert set(s) == {"max_drawdown", "cagr", "calmar", "omega"}
    assert s["max_drawdown"] == pytest.approx(0.1)
    assert s["cagr"] == pytest.approx(-0.01)
    assert s["calmar"] == pytest.approx(-0.1)
    assert s["omega"] == pytest.approx(1.0)


def test_validation():
    for bad in ([100.0], [100.0, 0.0], [100.0, -1.0], [100.0, math.inf], [100.0, math.nan]):
        with pytest.raises(ValueError):
            max_drawdown(bad)
    with pytest.raises(ValueError):
        cagr([1.0, 2.0], 0)
    with pytest.raises(ValueError):
        omega_ratio([])
