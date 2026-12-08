"""Ablation test suite for paper evolve fitness weighting (jobs #3505/#3647)."""

import json
import random

import pytest

from krakenbot.evolve.backtest import fitness
from krakenbot.evolve.fitness_ablation import (
    TERMS,
    ablate,
    components,
    kendall_tau,
    main,
    population_from_csv,
    rank_shift,
    variant,
)


def cand(seed, n=60, drift=0.001, vol=0.01, dd=0.05, trades=40):
    rng = random.Random(seed)
    return {"returns": [rng.gauss(drift, vol) for _ in range(n)],
            "max_drawdown": dd, "num_trades": trades}


POP = [cand(1), cand(2, drift=0.003), cand(3, dd=0.3), cand(4, trades=400),
       cand(5, vol=0.03), cand(6, drift=-0.002), cand(7, trades=150, dd=0.1)]


@pytest.mark.parametrize("m", POP)
def test_components_reproduce_live_fitness(m):
    assert sum(components(m).values()) == pytest.approx(fitness(m))
    assert ablate(m) == pytest.approx(fitness(m))
    assert variant(m) == pytest.approx(fitness(m))


def test_degenerate_inputs_match_live_sentinel():
    for m in ({}, {"returns": [0.01]}):
        assert components(m) is None
        assert ablate(m, ["sharpe"]) == fitness(m) == -100.0
        assert variant(m) == -100.0


def test_dropping_a_term_removes_exactly_that_term():
    m = POP[2]
    c = components(m)
    for t in TERMS:
        assert ablate(m, [t]) == pytest.approx(fitness(m) - c[t])
    assert ablate(m, TERMS) == 0.0
    with pytest.raises(ValueError):
        ablate(m, ["nope"])


def test_drawdown_ablation_helps_high_drawdown_candidates_most():
    gain = [ablate(m, ["drawdown"]) - fitness(m) for m in POP]
    assert gain[2] == max(gain)            # dd=0.3 benefits most
    assert gain[2] == pytest.approx(20 * 0.3)


def test_trade_penalty_only_affects_over_100_trades():
    for m in POP:
        delta = ablate(m, ["trades"]) - fitness(m)
        assert delta == pytest.approx(0.01 * max(0, m["num_trades"] - 100))


def test_variant_weights_scale_terms_and_reject_negative():
    m = POP[0]
    c = components(m)
    assert variant(m, w_drawdown=2.0) == pytest.approx(fitness(m) + c["drawdown"])
    assert variant(m, 0, 0, 0, 0) == 0.0
    with pytest.raises(ValueError):
        variant(m, w_sharpe=-1)


def test_kendall_tau_and_rank_shift():
    assert kendall_tau([1, 2, 3], [1, 2, 3]) == 1.0
    assert kendall_tau([1, 2, 3], [3, 2, 1]) == -1.0
    assert kendall_tau([1], [1]) is None
    with pytest.raises(ValueError):
        kendall_tau([1, 2], [1])
    same = rank_shift(POP, fitness, fitness)
    assert same == {"kendall_tau": 1.0, "top_k_overlap": 1.0, "winner_changed": False}


def test_ablating_drawdown_breaks_ties_the_penalty_was_resolving():
    same = cand(9)
    pair = [{**same, "max_drawdown": 0.0}, {**same, "max_drawdown": 0.5}]
    assert fitness(pair[0]) > fitness(pair[1])
    shift = rank_shift(pair, fitness, lambda m: ablate(m, ["drawdown"]))
    assert shift["kendall_tau"] == 0.0     # ablated scores tie


def test_population_and_cli(tmp_path, capsys):
    files = []
    for k in range(3):
        rng = random.Random(k)
        px, lines = 100.0, ["ts,open,high,low,close"]
        for i in range(600):
            px *= 1 + 0.004 * (1 if (i // 30) % 2 == 0 else -1) + rng.gauss(0, 0.002)
            lines.append(f"{i},{px},{px},{px},{px}")
        f = tmp_path / f"P{k}_15.csv"
        f.write_text("\n".join(lines))
        files.append(str(f))
    pop = population_from_csv(files)
    assert len(pop) == 3 and all(0 <= m["max_drawdown"] < 1 for m in pop)
    assert main(files + ["--top-k", "2"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["candidates"] == 3 and "drop_drawdown" in out["ablations"]
