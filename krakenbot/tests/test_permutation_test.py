"""Tests for krakenbot/evolve/permutation_test.py (jobs #5671/#5387/#5848/#6172/#6296, paper only)."""

import json
import math

import pytest

from krakenbot.evolve.permutation_test import (
    bar_permutation_pvalue,
    load_closes,
    main,
    sign_flip_pvalue,
    strategy_total,
    survey,
)


def test_sign_flip_small_p_for_consistent_wins_large_for_losses():
    assert sign_flip_pvalue([0.01] * 30, n=500) < 0.01
    assert sign_flip_pvalue([-0.01] * 30, n=500) > 0.99
    mixed = [0.01, -0.01] * 15
    assert 0.3 < sign_flip_pvalue(mixed, n=1000) <= 1.0


def test_sign_flip_is_seeded_and_never_zero():
    r = [0.02, -0.005, 0.01, 0.03, -0.01] * 4
    assert sign_flip_pvalue(r, n=300) == sign_flip_pvalue(r, n=300)
    assert sign_flip_pvalue([0.5] * 40, n=100) == pytest.approx(1 / 101)


def test_validation():
    with pytest.raises(ValueError):
        sign_flip_pvalue([])
    with pytest.raises(ValueError):
        sign_flip_pvalue([0.1], n=0)
    with pytest.raises(ValueError):
        strategy_total([1.0] * 50, 8, 3)
    with pytest.raises(ValueError):
        bar_permutation_pvalue([1.0] * 5, 3, 8)


def wave():
    return [100 - i for i in range(30)] + [70 + 2 * i for i in range(30)] + [130 - 3 * i for i in range(30)]


def test_strategy_total_matches_hand_trade():
    c = [float(x) for x in wave()]
    t0 = strategy_total(c, 3, 8, fee=0.0)
    assert t0 > 0  # buys the V bottom rally, sells on the way down
    assert strategy_total(c, 3, 8, fee=0.01) < t0
    assert strategy_total([100.0] * 60, 3, 8) == 0.0  # no crosses, no trades


def test_bar_permutation_detects_structure():
    c = [float(x) for x in wave()] * 1
    obs, p = bar_permutation_pvalue(c, 3, 8, n=100)
    assert obs > 0 and p < 0.2          # a clean V trend is not reproduced by shuffled bars
    rnd = [100 + math.sin(i * 12.9898) * 3 for i in range(120)]  # structureless wiggle
    _, p2 = bar_permutation_pvalue(rnd, 3, 8, n=100)
    assert 0 < p2 <= 1


def test_load_survey_and_cli(tmp_path, capsys):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{c},{c},{c},{c},{c},1,1" for i, c in enumerate(wave())] + ["bad,row"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_closes(p)) == 90
    out = survey([str(p)], 3, 8, n=50)
    assert out["files"] == 1 and out["expected_by_chance"] == 0.1
    assert main([str(p), "--fast", "3", "--slow", "8", "--n", "30"]) == 0
    assert json.loads(capsys.readouterr().out)["files"] == 1
