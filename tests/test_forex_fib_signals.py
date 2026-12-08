"""Tests for forexbot/fib_signals.py and fib_eval.py (job #3958, paper only)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forexbot"))

import fib_eval
from fib_signals import (
    confirmation,
    extension_levels,
    fib_pivots,
    find_swings,
    generate_signals,
    near_round_number,
    retracement_levels,
)


def test_retracement_and_extension_levels_up_leg():
    ret = retracement_levels(1.1000, 1.2000)
    assert ret[0.5] == pytest.approx(1.15)
    assert ret[0.618] == pytest.approx(1.2000 - 0.0618)
    ext = extension_levels(1.1000, 1.2000)
    assert ext[1.272] == pytest.approx(1.2272)
    assert ext[2.618] == pytest.approx(1.3618)


def test_levels_down_leg_mirror():
    ret = retracement_levels(1.2000, 1.1000)
    assert ret[0.382] == pytest.approx(1.1382)
    assert extension_levels(1.2000, 1.1000)[1.618] == pytest.approx(1.2 - 0.1618)


def test_fib_pivots():
    p = fib_pivots(110.0, 100.0, 105.0)
    assert p["P"] == pytest.approx(105.0)
    assert p["R1"] == pytest.approx(108.82)
    assert p["S2"] == pytest.approx(98.82)
    with pytest.raises(ValueError):
        fib_pivots(1.0, 2.0, 1.5)


def test_find_swings_alternate_and_no_lookahead():
    highs = [1, 2, 3, 2, 1, 2, 5, 2, 1, 2, 3]
    lows = [h - 0.5 for h in highs]
    sw = find_swings(highs, lows, left=2, right=2)
    assert [s.kind for s in sw] == ["high", "low", "high", "low"]
    assert [s.index for s in sw] == [2, 4, 6, 8]
    assert all(s.known_at == s.index + 2 for s in sw)


def test_confirmation_patterns():
    # Bullish pin bar: long lower wick, close near the high.
    assert confirmation(1.0, 1.02, 0.90, 1.015, 1.0, 1.0) == 1
    # Bearish pin bar.
    assert confirmation(1.0, 1.10, 0.98, 0.985, 1.0, 1.0) == -1
    # Bullish engulfing.
    assert confirmation(0.99, 1.06, 0.98, 1.05, 1.04, 1.00) == 1
    assert confirmation(1.0, 1.0, 1.0, 1.0, 1.0, 1.0) == 0


def test_round_number():
    assert near_round_number(1.10003, 0.0001)
    assert not near_round_number(1.10250, 0.0001)
    assert near_round_number(150.02, 0.01)


def _uptrend_pullback():
    # Down to a swing low, rally to a swing high, pull back to ~50 %, then a
    # bullish pin bar closing back above the 61.8 % level.
    closes = [1.1050, 1.1030, 1.1010, 1.1000, 1.1020, 1.1060, 1.1100, 1.1150,
              1.1200, 1.1180, 1.1160, 1.1140, 1.1120]
    o = [x + 0.0003 for x in closes]
    h = [x + 0.0008 for x in closes]
    lo = [x - 0.0008 for x in closes]
    # Swing high: make bar 8 the clear top.
    h[8] = 1.1220
    # Swing low at bar 3.
    lo[3] = 1.0990
    # Signal bar 12: wick into 50 % zone (~1.1105), close back up.
    o[12], h[12], lo[12], closes[12] = 1.1128, 1.1135, 1.1100, 1.1132
    return o, h, lo, closes


def test_generate_signal_on_pullback():
    o, h, lo, c = _uptrend_pullback()
    sigs = generate_signals(o, h, lo, c, 0.0001, left=2, right=2, min_leg_pips=20, min_score=2)
    assert len(sigs) == 1
    s = sigs[0]
    assert s.index == 12 and s.side == 1
    assert s.leg_start == pytest.approx(1.0990) and s.leg_end == pytest.approx(1.1220)
    leg = 1.1220 - 1.0990
    assert s.stop == pytest.approx(1.1220 - 0.786 * leg - 0.0002)
    assert s.target == pytest.approx(1.0990 + 1.272 * leg)
    assert s.stop < s.entry < s.target


def test_no_signal_when_min_score_too_high():
    o, h, lo, c = _uptrend_pullback()
    assert generate_signals(o, h, lo, c, 0.0001, left=2, right=2, min_leg_pips=20, min_score=5) == []


def test_validation():
    with pytest.raises(ValueError):
        generate_signals([1.0], [1.0, 2.0], [1.0], [1.0], 0.0001)
    with pytest.raises(ValueError):
        find_swings([1, 2], [1], 1, 1)


def test_simulate_pessimistic_and_spread():
    o = [1.0, 1.0, 1.0]
    h = [1.0, 1.02, 1.0]
    lo = [1.0, 0.98, 1.0]
    c = [1.0, 1.0, 1.0]
    # Bar 1 touches both stop and target: counted as the stop.
    j, px, why = fib_eval.simulate(o, h, lo, c, 0, 1, 1.0, 0.99, 1.01, 10)
    assert (j, px, why) == (1, 0.99, "stop")
    r, pnl = fib_eval._trade_r(1, 1.0, 0.99, 1.01, 0.001)
    assert r == pytest.approx(0.9) and pnl == pytest.approx(0.009)


def test_run_on_synthetic_candles_is_deterministic():
    o, h, lo, c = _uptrend_pullback()
    ext = 30
    series = {"times": [f"t{i:03d}" for i in range(len(c) + ext)],
              "open": o + [1.1132] * ext, "high": h + [1.1140] * ext,
              "low": lo + [1.1125] * ext, "close": c + [1.1132] * ext}
    candles = {"pairs": {"EUR_USD": series}}
    a = fib_eval.run(candles, n_random=5, min_score=2)
    b = fib_eval.run(candles, n_random=5, min_score=2)
    assert a == b
    assert set(a) >= {"signal", "walk_forward", "chance_baseline", "per_pair"}
