"""Tests for krakenbot/evolve/mc_robustness.py (jobs #3522/#3645, paper only)."""

import json

import pytest
from krakenbot.evolve.wf_stability import DEFAULT_GRID

from krakenbot.evolve.mc_robustness import (
    _path,
    _quantile,
    main,
    rank_candidates,
    robustness,
)

GOOD = [0.02, 0.03, -0.005, 0.025, 0.01, 0.015, -0.004, 0.03] * 6   # 48 trades
BAD = [-0.02, 0.005, -0.03, 0.004, -0.015, 0.002, -0.025, 0.006] * 6


def test_quantile_and_path():
    assert _quantile([1, 2, 3, 4, 5], 0.5) == 3
    assert _quantile([0, 10], 0.25) == 2.5
    with pytest.raises(ValueError):
        _quantile([], 0.5)
    final, dd = _path([0.1, -0.5, 0.2])
    assert final == pytest.approx(1.1 * 0.5 * 1.2 - 1)
    assert dd == pytest.approx(0.5)
    assert _path([-0.6, -0.9999999])[0] < 0


def test_good_candidate_is_robust_bad_is_not():
    g = robustness(GOOD, n_paths=300)
    b = robustness(BAD, n_paths=300)
    assert g["robust"] and g["p_profit"] > 0.95 and g["final_p5"] > 0
    assert not b["robust"] and b["p_profit"] < 0.2


def test_deterministic_and_seed_sensitive():
    a = robustness(GOOD, n_paths=200, seed=1)
    assert a == robustness(GOOD, n_paths=200, seed=1)
    assert a != robustness(GOOD, n_paths=200, seed=2)


def test_shuffle_keeps_final_equity_fixed():
    r = robustness(GOOD, n_paths=200, mode="shuffle")
    assert r["final_p5"] == pytest.approx(r["final_p95"])
    assert r["final_p50"] == pytest.approx(r["observed_final"])
    assert 0 <= r["max_dd_p50"] <= r["max_dd_p95"] <= 1


def test_block_bootstrap_runs_and_too_few_trades():
    assert robustness(GOOD, n_paths=100, block=4)["trades"] == 48
    few = robustness([0.1] * 5, n_paths=10)
    assert few["robust"] is False and "fewer" in few["reason"]


def test_ruin_probability_flags_deep_drawdowns():
    wild = [0.3, -0.4] * 20
    r = robustness(wild, n_paths=300, ruin_dd=0.5, min_p_profit=0.0)
    assert r["p_ruin"] > 0.05 and not r["robust"]


def test_validation():
    for kw in ({"mode": "x"}, {"n_paths": 0}, {"block": 0}, {"ruin_dd": 0}):
        with pytest.raises(ValueError):
            robustness(GOOD, **kw)
    with pytest.raises(ValueError):
        robustness([float("nan")] * 30)
    with pytest.raises(ValueError):
        robustness([-1.0] * 30)


def test_rank_candidates_orders_robust_first():
    rows = rank_candidates({"bad": BAD, "good": GOOD}, n_paths=200)
    assert [r["name"] for r in rows] == ["good", "bad"]


def test_cli_sweep(tmp_path, capsys):
    files = []
    for k in range(2):
        px, lines = 100.0, ["ts,open,high,low,close"]
        for i in range(1200):
            px *= 1.004 if (i // (20 + k)) % 2 == 0 else 0.997
            lines.append(f"{i},{px},{px},{px},{px}")
        f = tmp_path / f"A{k}_15.csv"
        f.write_text("\n".join(lines))
        files.append(str(f))
    assert main(files + ["--paths", "50"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert set(out) == {f"sma{f}/{s}" for f, s in DEFAULT_GRID}
    row = out["sma5/30"]
    assert row["candidates_evaluated"] <= 2
    assert 0 <= row["robust"] <= row["candidates_evaluated"]
