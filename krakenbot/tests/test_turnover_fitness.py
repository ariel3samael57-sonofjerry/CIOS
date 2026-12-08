"""Tests for krakenbot/evolve/turnover_fitness.py (jobs #1994/#4707, paper only)."""

import json

import pytest

from krakenbot.evolve.fitness_ablation import ablate
from krakenbot.evolve.turnover_fitness import (
    compare_weights,
    fitness_with_turnover,
    main,
    turnover,
)


def cand(trades, mean=0.004, dd=0.1):
    rets = [mean + (0.01 if i % 2 else -0.01) for i in range(trades)]
    return {"returns": rets, "max_drawdown": dd, "num_trades": trades}


def test_turnover_is_trades_per_day():
    assert turnover({"num_trades": 30}, 10) == 3.0


def test_turnover_needs_positive_days():
    with pytest.raises(ValueError):
        turnover({"num_trades": 1}, 0)


def test_weight_zero_equals_base_fitness():
    m = cand(20)
    assert fitness_with_turnover(m, 5, 0.0) == pytest.approx(ablate(m))


def test_penalty_scales_with_turnover_and_weight():
    m = cand(20)
    a = fitness_with_turnover(m, 5, 0.15)
    assert a == pytest.approx(ablate(m) - 0.15 * 4.0)
    assert fitness_with_turnover(m, 5, 0.3) < a
    assert fitness_with_turnover(m, 10, 0.15) > a  # same trades over more days churns less


def test_degenerate_candidate_stays_minus_100():
    assert fitness_with_turnover({"returns": [], "num_trades": 0}, 5) == -100.0


def test_negative_weight_rejected():
    with pytest.raises(ValueError):
        fitness_with_turnover(cand(5), 1, -0.1)


def test_high_turnover_candidate_loses_rank_as_weight_grows():
    busy, calm = cand(60, mean=0.006), cand(8, mean=0.0055)
    pop, days = [busy, calm], [10.0, 10.0]
    r = compare_weights(pop, days, weights=(0.0, 5.0), top_k=1)
    assert r["0.0"]["winner_changed"] is False
    assert r["5.0"]["winner_changed"] is True


def test_cli(tmp_path, capsys):
    import math

    p = tmp_path / "x.csv"
    closes = [100 + 10 * math.sin(i / 8) for i in range(500)]
    lines = ["ts,open,high,low,close,vwap,volume,count"]
    lines += [f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(closes)]
    p.write_text("\n".join(lines) + "\n")
    assert main([str(p)]) == 0
    assert json.loads(capsys.readouterr().out)["candidates"] == 1
