"""Tests for krakenbot/evolve/ga_operators.py (jobs #6063/#6065/#6168/#4785, paper only)."""

import json
import random

import pytest

from krakenbot.evolve.ga_operators import (
    blend_crossover,
    evolve,
    load_closes,
    main,
    mutate,
    mutation_rate,
    one_point_crossover,
    pooled_fitness,
    random_genome,
    sma_mean_trade,
    tournament,
    uniform_crossover,
)

B = {"a": (0, 10, False), "b": (1, 9, True), "c": (-5, 5, False)}
P1 = {"a": 1.0, "b": 2, "c": -3.0}
P2 = {"a": 9.0, "b": 8, "c": 4.0}


def test_random_genome_in_bounds_and_int_genes_are_int():
    rng = random.Random(1)
    for _ in range(50):
        g = random_genome(B, rng)
        assert 0 <= g["a"] <= 10 and 1 <= g["b"] <= 9 and -5 <= g["c"] <= 5
        assert isinstance(g["b"], int)


def test_uniform_and_one_point_take_genes_from_parents_only():
    rng = random.Random(2)
    for _ in range(30):
        u = uniform_crossover(P1, P2, rng)
        assert all(u[k] in (P1[k], P2[k]) for k in B)
        o = one_point_crossover(P1, P2, rng)
        assert all(o[k] in (P1[k], P2[k]) for k in B)
        flags = [o[k] == P1[k] for k in B]
        assert flags == sorted(flags, reverse=True)  # prefix from parent 1, suffix from parent 2


def test_crossover_requires_same_genes():
    with pytest.raises(ValueError):
        uniform_crossover(P1, {"a": 1.0}, random.Random(0))
    with pytest.raises(ValueError):
        one_point_crossover(P1, {"a": 1.0}, random.Random(0))
    with pytest.raises(ValueError):
        blend_crossover(P1, {"a": 1.0}, B, random.Random(0))


def test_blend_stays_in_bounds_and_can_leave_parent_interval():
    rng = random.Random(3)
    outside = 0
    for _ in range(300):
        c = blend_crossover(P1, P2, B, rng, alpha=0.3)
        assert 0 <= c["a"] <= 10 and 1 <= c["b"] <= 9 and -5 <= c["c"] <= 5
        outside += c["a"] < 1.0 or c["a"] > 9.0
    assert outside > 0


def test_mutation_rate_schedule():
    assert mutation_rate(0, 10, 0.3, 0.05) == 0.3
    assert mutation_rate(9, 10, 0.3, 0.05) == pytest.approx(0.05)
    assert mutation_rate(99, 10, 0.3, 0.05) == pytest.approx(0.05)
    assert mutation_rate(0, 1) == 0.3
    with pytest.raises(ValueError):
        mutation_rate(0, 10, 0.1, 0.5)


def test_mutate_rate_zero_and_one():
    rng = random.Random(4)
    assert mutate(P1, B, rng, 0.0) == P1
    m = mutate(P1, B, rng, 1.0, sigma=0.5)
    assert m != P1 and 0 <= m["a"] <= 10 and 1 <= m["b"] <= 9 and isinstance(m["b"], int)


def test_tournament_prefers_fitter_and_validates():
    pop = [{"x": 0}, {"x": 1}, {"x": 2}]
    fits = [0.0, 1.0, 2.0]
    rng = random.Random(5)
    picks = [tournament(pop, fits, rng, k=3)["x"] for _ in range(200)]
    assert picks.count(2) > picks.count(0)
    with pytest.raises(ValueError):
        tournament(pop, fits[:2], rng)


def test_evolve_finds_optimum_and_is_deterministic():
    bounds = {"x": (0, 100, True), "y": (0, 100, True)}

    def fit(g):
        return -((g["x"] - 70) ** 2 + (g["y"] - 20) ** 2)

    r = evolve(fit, bounds, pop_size=20, gens=25, seed=7)
    assert r["history"] == sorted(r["history"])      # elitism: best never gets worse
    assert r["fitness"] > -50                          # near (70, 20); random start is ~ -3000
    assert evolve(fit, bounds, pop_size=20, gens=25, seed=7) == r
    assert r["evaluations"] <= 20 * 26
    with pytest.raises(ValueError):
        evolve(fit, bounds, pop_size=1)


def wave():
    return [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]


def test_sma_mean_trade_and_pooled_fitness():
    c = [float(x) for x in wave()]
    tot, n = sma_mean_trade(c, 3, 8)
    assert n >= 1 and tot > 0
    assert sma_mean_trade(c, 8, 3) == (0.0, 0)
    f = pooled_fitness([c])
    assert f({"fast": 3, "slow": 21}) == f({"fast": 3, "slow": 21})
    assert pooled_fitness([[100.0] * 60])({"fast": 3, "slow": 21}) == -1.0   # no trades


def test_load_and_cli(tmp_path, capsys):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(wave() * 2)] + ["bad,row"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_closes(p)) == 180
    assert main([str(p), "--seed", "1"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["files"] == 1 and out["ga_evals"] > 0
