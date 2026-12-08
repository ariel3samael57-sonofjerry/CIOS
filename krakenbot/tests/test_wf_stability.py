"""Tests for krakenbot/evolve/wf_stability.py (jobs #3501/#3648, paper only)."""

import json
import math
import random

import pytest

from krakenbot.evolve.wf_stability import (
    DEFAULT_GRID,
    fold_scores,
    load_closes,
    main,
    report,
    sma,
    sma_trade_returns,
    spearman,
    stability,
)


def trend(n, drift=0.002, noise=0.0, seed=1):
    rng = random.Random(seed)
    px, out = 100.0, []
    for _ in range(n):
        px *= 1 + drift + rng.gauss(0, noise)
        out.append(px)
    return out


def test_sma():
    assert sma([1, 2, 3, 4], 2) == [None, 1.5, 2.5, 3.5]
    with pytest.raises(ValueError):
        sma([1], 0)


def test_trade_returns_known_case():
    closes = [10] * 5 + [11, 12, 13, 14, 15] + [14, 12, 10, 8, 6]
    rets = sma_trade_returns(closes, 2, 4, fee=0.0)
    assert len(rets) == 1 and rets[0] > 0
    with pytest.raises(ValueError):
        sma_trade_returns(closes, 5, 3)


def test_open_trade_closed_at_end_and_fee():
    closes = [10] * 5 + [11, 12, 13, 14, 15, 16]
    free = sma_trade_returns(closes, 2, 4, fee=0.0)
    paid = sma_trade_returns(closes, 2, 4, fee=0.01)
    assert len(free) == len(paid) == 1
    assert paid[0] < free[0] - 0.019


def test_spearman():
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert spearman([1, 1, 1], [1, 2, 3]) is None
    assert spearman([1, 2, 2, 3], [1, 2, 2, 3]) == pytest.approx(1.0)  # ties
    with pytest.raises(ValueError):
        spearman([1], [1])


def test_stability_identical_folds_is_perfect():
    row = [0.1, 0.3, 0.2, 0.5]
    s = stability([row, row, row])
    assert s["modal_share"] == 1.0
    assert s["mean_rank_corr"] == pytest.approx(1.0)
    assert s["best_in_top_half"] == 1.0
    assert s["modal_best"] == 3


def test_stability_reversed_folds_is_unstable():
    row = [0.1, 0.2, 0.3, 0.4]
    s = stability([row, row[::-1]])
    assert s["mean_rank_corr"] == pytest.approx(-1.0)
    assert s["best_in_top_half"] == 0.0
    assert s["modal_share"] == 0.5
    with pytest.raises(ValueError):
        stability([row])


def test_fold_scores_shape_and_validation():
    closes = trend(2000, noise=0.01)
    sc = fold_scores(closes, n_folds=4)
    assert len(sc) == 4 and all(len(r) == len(DEFAULT_GRID) for r in sc)
    with pytest.raises(ValueError):
        fold_scores(closes[:100], n_folds=4)
    with pytest.raises(ValueError):
        fold_scores(closes, n_folds=1)


def test_folds_are_disjoint_in_time():
    # A series that is flat except in fold 3 must only score in fold 3.
    closes = [100.0] * 1500 + trend(500, drift=0.01)
    closes = [x * (1 + 0.0 * i) for i, x in enumerate(closes)]
    sc = fold_scores(closes, n_folds=4)
    assert all(v == 0 for v in sc[0] + sc[1] + sc[2])


def test_metrics_bounded_and_deterministic():
    closes = trend(3000, drift=0.0, noise=0.01, seed=5)
    a = stability(fold_scores(closes))
    b = stability(fold_scores(closes))
    assert a == b
    assert -1.0 <= a["mean_rank_corr"] <= 1.0
    assert 1 / a["folds"] <= a["modal_share"] <= 1.0
    assert 0.0 <= a["best_in_top_half"] <= 1.0


def test_constant_scores_have_no_rank_correlation():
    s = stability([[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    assert s["mean_rank_corr"] is None


def test_report_and_cli(tmp_path, capsys):
    p = tmp_path / "A_15.csv"
    short = tmp_path / "B_15.csv"
    closes = trend(1600, noise=0.01, seed=9)
    p.write_text("ts,open,high,low,close\n" + "\n".join(
        f"{i},{c},{c},{c},{c}" for i, c in enumerate(closes)) + "\n9,x,x,x,bad\n")
    short.write_text("ts,open,high,low,close\n1,1,1,1,1\n")
    assert len(load_closes(p)) == 1600
    rep = report([p, short])
    assert rep["files_scored"] == 1 and rep["files_skipped"] == 1
    assert math.isfinite(rep["mean_modal_share"])
    assert main([str(p), str(short), "--summary-only"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert "per_file" not in out and out["files_scored"] == 1
