"""Tests for krakenbot/r_multiple.py (job #5345, paper only)."""

import json

import pytest

from krakenbot.r_multiple import (
    histogram,
    load_r_multiples,
    main,
    percentile,
    summarise,
)


def write(tmp_path, events):
    p = tmp_path / "j.jsonl"
    p.write_text("\n".join(json.dumps(e) for e in events) + "\n")
    return str(p)


def pos(ts, pair="A", atr=2.0, qty=10.0):
    return {"ts": ts, "event": "PAPER_POSITION", "pair": pair, "atr_value": atr, "qty": qty}


def ex(ts, pnl, pair="A"):
    return {"ts": ts, "event": "PAPER_EXIT", "pair": pair, "pnl": pnl}


def test_r_is_pnl_over_atr_cash(tmp_path):
    r, un = load_r_multiples(write(tmp_path, [pos(1), ex(2, 40.0)]))
    assert r == [2.0] and un == 0  # risk = 2*10 = 20


def test_unmatched_exit_counted(tmp_path):
    r, un = load_r_multiples(write(tmp_path, [ex(1, 5.0), pos(2), ex(3, -20.0)]))
    assert r == [-1.0] and un == 1


def test_missing_atr_is_unmatched(tmp_path):
    r, un = load_r_multiples(write(tmp_path, [pos(1, atr=0), ex(2, 5.0)]))
    assert r == [] and un == 1


def test_positions_matched_per_pair_fifo(tmp_path):
    ev = [pos(1, "A", 1, 10), pos(2, "B", 2, 10), ex(3, 10, "B"), ex(4, 10, "A")]
    r, _ = load_r_multiples(write(tmp_path, ev))
    assert r == [0.5, 1.0]


def test_percentile_interpolates():
    assert percentile([0, 10], 0.5) == 5
    assert percentile([1, 2, 3], 0.0) == 1 and percentile([1, 2, 3], 1.0) == 3
    with pytest.raises(ValueError):
        percentile([], 0.5)


def test_histogram_bins_floor():
    assert histogram([-0.2, 0.1, 0.4, 0.5, 1.2], 0.5) == {"-0.50": 1, "0.00": 2, "0.50": 1, "1.00": 1}


def test_summarise_values():
    s = summarise([2.0, -1.0, 1.0, -1.0], unmatched=3)
    assert s["trades"] == 4 and s["unmatched"] == 3
    assert abs(s["expectancy_r"] - 0.25) < 1e-12
    assert s["win_rate"] == 0.5
    assert s["avg_win_r"] == 1.5 and s["avg_loss_r"] == -1.0
    assert s["min_r"] == -1.0 and s["max_r"] == 2.0


def test_summarise_empty():
    assert summarise([], 2) == {"trades": 0, "unmatched": 2}


def test_cli(tmp_path, capsys):
    assert main([write(tmp_path, [pos(1), ex(2, 20.0)])]) == 0
    assert json.loads(capsys.readouterr().out)["trades"] == 1
