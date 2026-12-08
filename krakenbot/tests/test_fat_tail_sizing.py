"""Tests for krakenbot/evolve/fat_tail_sizing.py (job #4753, paper only)."""

import json
import random

import pytest

from krakenbot.evolve.fat_tail_sizing import (
    bar_returns,
    compare,
    gaussian_pool,
    load_returns,
    main,
    moments,
    simulate,
    stress_tail,
)


def fat(n=4000, seed=1):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        out.append(rng.gauss(0.0002, 0.002) if rng.random() > 0.01 else rng.gauss(-0.02, 0.03))
    return [max(-0.9, r) for r in out]


def test_bar_returns_and_moments():
    assert bar_returns([1.0, 1.1, 0.99]) == pytest.approx([0.1, -0.1])
    m = moments(fat())
    assert m["excess_kurtosis"] > 3 and m["min"] < m["p01"] < m["p99"] <= m["max"]
    with pytest.raises(ValueError):
        moments([0.1, 0.2])
    g = moments(gaussian_pool(fat(), 20000, 3))
    assert abs(g["excess_kurtosis"]) < 0.5


def test_gaussian_control_matches_mean_and_sd():
    rets = fat()
    a, b = moments(rets), moments(gaussian_pool(rets, 50000, 2))
    assert b["sd"] == pytest.approx(a["sd"], rel=0.05)
    assert b["mean"] == pytest.approx(a["mean"], abs=0.0005)


def test_stress_tail_only_scales_the_left_tail():
    rets = fat()
    st = stress_tail(rets, 2.0)
    cut = sorted(rets)[int(0.01 * (len(rets) - 1))]
    for a, b in zip(rets, st, strict=True):
        assert b == a if a > cut else b <= a
    assert stress_tail(rets, 1.0) == [max(-0.99, r) for r in rets]
    with pytest.raises(ValueError):
        stress_tail(rets, 0.5)


def test_simulate_properties():
    sim = simulate([0.001] * 50, fractions=(0.5, 1.0), horizon=10, n_paths=20)
    for row in sim.values():
        assert row["p_dd30"] == 0.0 and row["p_ruin"] == 0.0
        assert row["p5_final"] == pytest.approx(row["median_final"])
    assert sim["1.0"]["median_final"] == pytest.approx(1.001 ** 10)
    wipe = simulate([-0.9], fractions=(1.0,), horizon=3, n_paths=5)
    assert wipe["1.0"]["p_ruin"] == 1.0 and wipe["1.0"]["p_dd30"] == 1.0
    assert simulate([0.1, -0.1], fractions=(0.0,), horizon=5, n_paths=5)["0.0"]["median_final"] == 1.0


def test_deterministic_and_validation():
    a = simulate(fat(500), n_paths=50, seed=1)
    assert a == simulate(fat(500), n_paths=50, seed=1)
    for kw in ({"horizon": 0}, {"n_paths": 0}, {"fractions": (3.0,)}):
        with pytest.raises(ValueError):
            simulate([0.01], **kw)
    with pytest.raises(ValueError):
        simulate([])


def test_fat_tails_hurt_more_than_gaussian_at_high_size():
    out = compare(fat(), fractions=(2.0,), horizon=96, n_paths=400, tail_scale=2.0)
    emp, gau, bad = (out["empirical"]["2.0"], out["gaussian_control"]["2.0"], out["tail_x2"]["2.0"])
    assert emp["p_dd30"] >= gau["p_dd30"]
    assert bad["p5_final"] <= emp["p5_final"]


def test_bigger_size_never_reduces_tail_risk():
    sim = simulate(fat(), fractions=(0.25, 1.0, 2.0), horizon=96, n_paths=300)
    dd = [sim[k]["p_dd30"] for k in ("0.25", "1.0", "2.0")]
    assert dd == sorted(dd)


def test_load_returns_clips_bad_ticks_and_cli(tmp_path, capsys):
    p = tmp_path / "A_15.csv"
    closes = [100 + (i % 5) * 0.1 for i in range(400)]
    closes[200] = 1000.0     # bad tick: +900 % then -99 %
    p.write_text("ts,open,high,low,close\n" + "\n".join(f"{i},0,0,0,{c}" for i, c in enumerate(closes)) + "\n1,x,x,x,bad\n")
    rets = load_returns([p])
    assert len(rets) == len(closes) - 1 - 2 and max(rets) < 0.5
    assert main([str(p), "--paths", "20", "--horizon", "10"]) == 0
    assert "gaussian_control" in json.loads(capsys.readouterr().out)
