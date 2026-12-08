"""Tests for krakenbot/streaks.py (job #5090, paper only)."""

import json

from krakenbot.streaks import (
    analyse,
    load_pnls,
    longest_run_p,
    loss_streaks,
    main,
    streak_histogram,
)


def test_loss_streaks_runs():
    assert loss_streaks([1, -1, -2, 3, -1, 2, -1, -1, -1]) == [2, 1, 3]


def test_loss_streaks_edge_cases():
    assert loss_streaks([]) == []
    assert loss_streaks([1, 2, 3]) == []
    assert loss_streaks([-1, -1]) == [2]


def test_zero_pnl_is_not_a_loss():
    assert loss_streaks([-1, 0, -1]) == [1, 1]


def test_histogram_sorted():
    assert streak_histogram([3, 1, 1, 2]) == {1: 2, 2: 1, 3: 1}


def test_longest_run_p_extremes():
    assert longest_run_p(10, 1.0, 10, sims=50) == 1.0
    assert longest_run_p(10, 0.0, 1, sims=50) == 0.0
    assert longest_run_p(5, 0.5, 6, sims=50) == 0.0


def test_longest_run_p_deterministic_and_monotone():
    a = longest_run_p(30, 0.4, 3, sims=2000)
    assert a == longest_run_p(30, 0.4, 3, sims=2000)
    assert longest_run_p(30, 0.4, 6, sims=2000) < a


def test_analyse_counts():
    r = analyse([-1, -1, 2, -1, 3], sims=500)
    assert r["trades"] == 5 and r["losses"] == 3
    assert r["longest"] == 2 and r["streak_count"] == 2
    assert r["histogram"] == {1: 1, 2: 1}
    assert abs(r["loss_rate"] - 0.6) < 1e-12


def test_load_pnls_orders_by_time_and_ignores_other_events(tmp_path):
    p = tmp_path / "j.jsonl"
    lines = [
        {"ts": 3, "event": "PAPER_EXIT", "pnl": -1.0},
        {"ts": 1, "event": "PAPER_EXIT", "pnl": 2.0},
        {"ts": 2, "event": "SIGNAL", "pnl": 99},
        {"ts": 4, "event": "PAPER_EXIT"},
    ]
    p.write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
    assert load_pnls(str(p)) == [2.0, -1.0]


def test_cli(tmp_path, capsys):
    p = tmp_path / "j.jsonl"
    p.write_text("\n".join(json.dumps({"ts": i, "event": "PAPER_EXIT", "pnl": (-1) ** i}) for i in range(6)))
    assert main([str(p), "--sims", "200"]) == 0
    assert json.loads(capsys.readouterr().out)["trades"] == 6
