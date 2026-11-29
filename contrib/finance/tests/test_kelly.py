"""Kelly Criterion optimizer for paper position sizing (#685)."""

import pytest

from cios_finance.risk.kelly import (
    kelly_fraction,
    kelly_position_size,
    optimize_kelly_fraction,
)


def test_kelly_fraction_known_values():
    # W=0.6, R=2 -> 0.6 - 0.4/2 = 0.4.
    assert kelly_fraction(0.6, 2.0) == pytest.approx(0.4)
    # No edge: W=0.4, R=1 -> 0.4 - 0.6 = -0.2 -> floored at 0.
    assert kelly_fraction(0.4, 1.0) == 0.0
    assert kelly_fraction(0, 2.0) == 0.0
    assert kelly_fraction(0.6, 0) == 0.0


def test_optimize_kelly_fraction_picks_growth_max():
    # 60% wins at 2:1, 40% losses at 1:1. Full Kelly is 0.4; the grid's
    # best growth should be at or near it, never above the cap, and the
    # empirical win rate / payoff must be reported.
    trades = [(True, 2.0)] * 6 + [(False, 1.0)] * 4
    res = optimize_kelly_fraction(trades)
    assert res["win_rate"] == pytest.approx(0.6)
    assert res["payoff"] == pytest.approx(2.0)
    assert res["fraction"] == pytest.approx(0.5)  # grid point nearest 0.4
    assert res["log_growth"] > 0
    # A losing history optimizes to no bet.
    bad = optimize_kelly_fraction([(True, 1.0)] * 2 + [(False, 1.0)] * 8)
    assert bad["fraction"] == 0.0 and bad["log_growth"] == 0.0
    # Empty / unusable history is safe.
    assert optimize_kelly_fraction([])["fraction"] == 0.0
    assert optimize_kelly_fraction([(True, 0.0)])["fraction"] == 0.0


def test_optimize_respects_max_fraction():
    trades = [(True, 2.0)] * 6 + [(False, 1.0)] * 4
    res = optimize_kelly_fraction(trades, max_fraction=0.1)
    assert res["fraction"] == pytest.approx(0.1)


def test_kelly_position_size_caps_and_floors():
    # W=0.6, R=2, fraction 0.1 -> Kelly 0.04 of equity = $400 on $10k.
    assert kelly_position_size(0.6, 2.0, 10_000) == pytest.approx(400.0)
    # Cap binds: W=0.9, R=5, fraction 1.0 -> Kelly 0.88 -> capped at 8%.
    assert kelly_position_size(0.9, 5.0, 10_000, fraction=1.0) == pytest.approx(800.0)
    # No edge -> zero size; non-positive equity -> zero size.
    assert kelly_position_size(0.4, 1.0, 10_000) == 0.0
    assert kelly_position_size(0.6, 2.0, 0) == 0.0
