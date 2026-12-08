"""Tests for krakenbot/vol_regimes.py (job #4659, paper only)."""

import json
import random

import pytest

from krakenbot.vol_regimes import (
    analyse,
    block_vols,
    kmeans_1d,
    load_closes,
    log_returns,
    main,
    normalise,
    transitions,
)


def series(vols, block=16, seed=1):
    """Closes whose per-block volatility follows ``vols``."""
    rng = random.Random(seed)
    px, out = 100.0, [100.0]
    for v in vols:
        for _ in range(block):
            px *= 1 + rng.gauss(0, v)
            out.append(px)
    return out


def test_log_returns_and_block_vols():
    assert log_returns([1.0, 1.0])[0] == 0.0
    assert block_vols([1.0] * 40, 8) == [0.0] * 4
    with pytest.raises(ValueError):
        block_vols([1.0] * 10, 2)


def test_block_vols_track_true_volatility():
    bv = block_vols(series([0.001] * 20 + [0.01] * 20), 16)
    assert len(bv) == 40
    assert sum(bv[20:]) / 20 > 5 * sum(bv[:20]) / 20


def test_normalise():
    assert normalise([1, 2, 3]) == [0.5, 1.0, 1.5]
    assert normalise([]) == []
    assert normalise([0, 0, 0]) == [0.0, 0.0, 0.0]
    assert normalise([1, 3]) == [0.5, 1.5]


def test_kmeans_separates_clear_clusters_and_orders_centres():
    vals = [0.1, 0.12, 0.09, 1.0, 1.1, 0.95, 5.0, 5.2, 4.9]
    centres, labels = kmeans_1d(vals, 3)
    assert centres == sorted(centres)
    assert labels == [0, 0, 0, 1, 1, 1, 2, 2, 2]
    assert centres[2] == pytest.approx(5.033, abs=0.01)
    assert (centres, labels) == kmeans_1d(vals, 3)          # deterministic
    with pytest.raises(ValueError):
        kmeans_1d([1.0], 3)
    with pytest.raises(ValueError):
        kmeans_1d([1.0, 2.0], 0)


def test_transitions_rows_sum_to_one_or_zero():
    t = transitions([[0, 0, 1, 1, 1, 0]], 3)
    assert t[0] == [0.5, 0.5, 0.0] and t[1] == pytest.approx([1 / 3, 2 / 3, 0.0])
    assert t[2] == [0.0, 0.0, 0.0]
    # sequences do not bleed into each other
    assert transitions([[0], [1]], 2) == [[0.0, 0.0], [0.0, 0.0]]


def test_persistent_regimes_are_detected():
    # Alternating long calm / wild stretches -> strong persistence.
    vols = ([0.001] * 15 + [0.01] * 15) * 3
    out = analyse({"A": series(vols, seed=2), "B": series(vols, seed=3)}, k=2)
    assert out["pairs"] == 2 and out["blocks"] == 180
    assert all(p > 0.8 for p in out["persistence"])
    assert out["mean_next_block_vol"][1] > out["mean_next_block_vol"][0]
    assert sum(out["shares"]) == pytest.approx(1.0)


def test_iid_volatility_shows_weak_persistence():
    rng = random.Random(5)
    vols = [rng.choice([0.002, 0.004, 0.008]) for _ in range(300)]
    out = analyse({"A": series(vols, seed=6)}, k=3)
    assert max(abs(p - s) for p, s in zip(out["persistence"], out["persistence_iid"], strict=True)) < 0.2


def test_short_or_flat_series_dropped_and_cli(tmp_path, capsys):
    out = analyse({"flat": [1.0] * 400, "tiny": [1.0, 2.0], "ok": series([0.003] * 10 + [0.01] * 10)}, k=2)
    assert out["pairs"] == 1
    p = tmp_path / "A_15.csv"
    closes = series([0.002] * 12 + [0.01] * 12)
    p.write_text("ts,open,high,low,close\n" + "\n".join(f"{i},0,0,0,{c}" for i, c in enumerate(closes)) + "\n1,x,x,x,bad\n")
    assert len(load_closes(p)) == len(closes)
    assert main([str(p), "--k", "2"]) == 0
    assert json.loads(capsys.readouterr().out)["k"] == 2
