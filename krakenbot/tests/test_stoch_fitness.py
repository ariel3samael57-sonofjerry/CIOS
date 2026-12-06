"""Job #2564: stochastic oscillator in paper evolve fitness."""

import math
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot.evolve import stoch_fitness as sf


def wave(n=600, period=40, amp=5.0):
    c = [100 + amp * math.sin(2 * math.pi * i / period) for i in range(n)]
    return [x + 0.3 for x in c], [x - 0.3 for x in c], c


def test_stochastic_known_value():
    h = [10, 11, 12, 13, 14]
    lo = [8, 9, 10, 11, 12]
    c = [9, 10, 11, 12, 13]
    k, d = sf.stochastic(h, lo, c, k_period=3, smooth=1, d_period=2)
    assert k[:2] == [None, None]
    # window 10..12 highs, 8..10 lows, close 11 -> (11-8)/(12-8) = 75
    assert k[2] == pytest.approx(75.0)
    assert d[2] is None
    assert d[3] == pytest.approx((k[2] + k[3]) / 2)


def test_bounds_and_flat_range():
    h, lo, c = wave()
    k, d = sf.stochastic(h, lo, c)
    vals = [x for x in k + d if x is not None]
    assert all(0.0 <= x <= 100.0 for x in vals)
    k, _ = sf.stochastic([1.0] * 20, [1.0] * 20, [1.0] * 20)
    assert k[-1] == 50.0


def test_backtest_profits_on_mean_reverting_wave():
    res = sf.backtest(*wave())
    assert res.trades >= 5
    assert res.net_return > 0
    assert res.wins >= res.trades - 1


def test_fees_reduce_return():
    lo_fee = sf.backtest(*wave(), fee=0.0)
    hi_fee = sf.backtest(*wave(), fee=0.01)
    assert lo_fee.trades == hi_fee.trades
    assert hi_fee.net_return < lo_fee.net_return


def test_downtrend_loses_and_has_drawdown():
    n = 400
    c = [200 - 0.2 * i + 2 * math.sin(i / 3) for i in range(n)]
    res = sf.backtest([x + 0.5 for x in c], [x - 0.5 for x in c], c)
    assert res.net_return < 0
    assert res.max_drawdown > 0


def test_fitness_idle_penalty_and_evaluator():
    idle = sf.BacktestResult(0, 0, 0.0, 0.0, 0.0)
    assert sf.fitness(idle) == pytest.approx(-0.05)
    h, lo, c = wave()
    rows = [[i, c[i], h[i], lo[i], c[i]] for i in range(len(c))]
    ev = sf.make_evaluator(rows)
    good = ev({"k_period": 14, "oversold": 20, "overbought": 80, "iteration": 3})
    assert good > 0
    assert ev({"oversold": 90, "overbought": 10}) == float("-inf")
    assert ev({"k_period": 1}) == float("-inf")


def test_validation():
    with pytest.raises(ValueError):
        sf.StochGenome(k_period=1)
    with pytest.raises(ValueError):
        sf.stochastic([1, 2], [1], [1, 2])
    with pytest.raises(ValueError):
        sf.stochastic([1.0, float("nan")], [1, 1], [1, 1])
