"""Tests for the paper evolve multi-objective fitness pieces (job #4664).

Covers krakenbot.evolve.backtest.fitness (risk-adjusted weighting),
krakenbot.evolve.pareto_front (dominates / pareto_front) and
krakenbot.evolve.grid_search. Pure functions, paper only, no I/O.
"""

import math

import pytest

from krakenbot.evolve.backtest import fitness
from krakenbot.evolve.grid_search import grid_search, paper_fitness
from krakenbot.evolve.pareto_front import dominates, pareto_front

STEADY = [0.01, -0.005, 0.012, -0.004, 0.008, 0.002]


def _expected(returns, max_dd, trades):
    n = len(returns)
    mean = sum(returns) / n
    var = sum((r - mean) ** 2 for r in returns) / (n - 1)
    sharpe = mean / math.sqrt(var) * math.sqrt(252) if var > 0 else 0.0
    down = [r for r in returns if r < 0]
    if down:
        dd = math.sqrt(sum(r * r for r in down) / len(down))
        sortino = mean / dd * math.sqrt(252) if dd > 0 else 0.0
    else:
        sortino = sharpe
    return (sharpe + sortino) / 2 - 20 * max_dd - 0.01 * max(0, trades - 100)


def test_fitness_matches_formula():
    m = {"returns": STEADY, "max_drawdown": 0.03, "num_trades": 40}
    assert fitness(m) == pytest.approx(_expected(STEADY, 0.03, 40))


def test_fitness_degenerate_inputs():
    assert fitness({}) == -100.0
    assert fitness({"returns": [0.01]}) == -100.0
    flat = fitness({"returns": [0.0, 0.0, 0.0], "max_drawdown": 0.0})
    assert flat == 0.0


def test_drawdown_weight_is_20x():
    base = fitness({"returns": STEADY, "max_drawdown": 0.0, "num_trades": 0})
    worse = fitness({"returns": STEADY, "max_drawdown": 0.10, "num_trades": 0})
    assert base - worse == pytest.approx(2.0)


def test_trade_penalty_only_above_100():
    m = {"returns": STEADY, "max_drawdown": 0.0}
    f100 = fitness({**m, "num_trades": 100})
    assert fitness({**m, "num_trades": 0}) == pytest.approx(f100)
    assert f100 - fitness({**m, "num_trades": 150}) == pytest.approx(0.5)


def test_no_losses_uses_sharpe_for_sortino():
    r = [0.01, 0.02, 0.015]
    assert fitness({"returns": r, "max_drawdown": 0.0}) == pytest.approx(_expected(r, 0.0, 0))


def test_higher_return_same_risk_scores_higher():
    lo = [r * 0.5 + 0.0005 for r in STEADY]
    hi = [r * 0.5 + 0.003 for r in STEADY]
    def mk(r):
        return {"returns": r, "max_drawdown": 0.02, "num_trades": 10}

    assert fitness(mk(hi)) > fitness(mk(lo))


def test_dominates():
    assert dominates((1, 1), (2, 2))
    assert dominates((1, 2), (1, 3))
    assert not dominates((1, 1), (1, 1))      # equal: no strict improvement
    assert not dominates((1, 3), (2, 2))      # trade-off
    assert not dominates((2, 2), (1, 1))


def test_pareto_front_minimization():
    pop = ["a", "b", "c", "d", "e"]
    objs = [(1, 5), (2, 2), (5, 1), (3, 3), (2, 2)]
    # d is dominated by b; b and e are equal duplicates, both kept.
    assert pareto_front(pop, objs) == ["a", "b", "c", "e"]


def test_pareto_front_edge_cases():
    assert pareto_front([], []) == []
    assert pareto_front(["x"], [(1, 1)]) == ["x"]
    assert pareto_front(["x", "y"], [(1, 1), (2, 2)]) == ["x"]


def test_grid_search_and_paper_fitness():
    assert paper_fitness([0.05]) == 0
    assert paper_fitness([0.10]) == pytest.approx(-0.05)
    score, combo = grid_search(paper_fitness, [[0.01, 0.05, 0.1]])
    assert (score, combo) == (0, (0.05,))
    score, combo = grid_search(lambda c: c[0] * c[1], [[1, 2], [3, 4]])
    assert (score, combo) == (8, (2, 4))
