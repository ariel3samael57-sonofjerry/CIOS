"""Tests for krakenbot/evolve/mtf_alignment.py (jobs #3590/#3653, paper only)."""

import json
import random

import pytest

from krakenbot.evolve.mtf_alignment import (
    alignment,
    allow_long,
    allow_short,
    ema,
    evaluate,
    forward_returns,
    main,
    pooled,
    resample_closes,
    trend_states,
)


def walk(n, drift=0.0, vol=0.01, seed=1):
    rng = random.Random(seed)
    px, out = 100.0, []
    for _ in range(n):
        px *= 1 + drift + rng.gauss(0, vol)
        out.append(px)
    return out


def test_ema_and_validation():
    assert ema([2, 2, 2], 3) == [2, 2, 2]
    assert ema([1, 3], 3)[1] == pytest.approx(2.0)
    with pytest.raises(ValueError):
        ema([1], 0)


def test_trend_states_up_down_flat():
    up = [100 + i for i in range(60)]
    down = [200 - i for i in range(60)]
    assert trend_states(up)[-1] == 1
    assert trend_states(down)[-1] == -1
    assert set(trend_states([100.0] * 30)) == {0}


def test_resample_closes_only_complete_groups():
    assert resample_closes([1, 2, 3, 4, 5, 6, 7], 3) == [3, 6]
    assert resample_closes([1, 2], 3) == []
    with pytest.raises(ValueError):
        resample_closes([1], 0)


def test_alignment_full_in_clean_trend_and_signs():
    up = [100 * 1.002 ** i for i in range(800)]
    sc = alignment(up)
    assert sc[-1] == 1.0 and allow_long(sc[-1]) and not allow_short(sc[-1])
    down = [100 * 0.998 ** i for i in range(800)]
    assert alignment(down)[-1] == -1.0 and allow_short(alignment(down)[-1])


def test_alignment_bounded_and_short_history_is_neutralish():
    sc = alignment(walk(1500, vol=0.02))
    assert all(-1.0 <= x <= 1.0 for x in sc)
    # Before the first higher bar completes only the base state counts.
    assert alignment([100 + i for i in range(10)])[0] == 0.0


def test_no_lookahead_truncation_invariance():
    closes = walk(1200, vol=0.015, seed=4)
    full = alignment(closes)
    for cut in range(100, 1200, 57):
        assert alignment(closes[:cut]) == full[:cut]


def test_higher_bar_not_used_until_completed():
    # Spike inside the first 4-bar group must not change bar 2's score.
    a = [100.0] * 40 + [100 + i for i in range(40)]
    b = a[:]
    b[43] = 500.0              # inside a 4-bar group that completes at index 43
    assert alignment(a)[42] == alignment(b)[42]


def test_forward_returns_and_evaluate_buckets_partition():
    assert forward_returns([1, 2, 4], 1) == [1.0, 1.0, None]
    r = evaluate(walk(3000, seed=2))
    n = sum(r[k]["n"] for k in ("long_aligned", "short_aligned", "not_aligned"))
    assert n == r["all"]["n"] > 0


def test_aligned_long_beats_chance_in_a_trending_series():
    closes = walk(4000, drift=0.0015, vol=0.004, seed=7)
    r = evaluate(closes, horizon=8)
    assert r["long_aligned"]["mean"] > 0


def test_cli_and_pooled(tmp_path, capsys):
    p = tmp_path / "A_15.csv"
    short = tmp_path / "B_15.csv"
    closes = walk(1500, seed=3)
    p.write_text("ts,open,high,low,close\n" + "\n".join(
        f"{i},{c},{c},{c},{c}" for i, c in enumerate(closes)) + "\n9,x,x,x,bad\n")
    short.write_text("ts,open,high,low,close\n1,1,1,1,1\n")
    assert pooled([p, short])["files"] == 1
    assert main([str(p), "--horizon", "8"]) == 0
    assert json.loads(capsys.readouterr().out)["all"]["n"] > 0
    assert not allow_long(0.5) and allow_long(0.5, 0.5)
