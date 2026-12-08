"""Verification tests for the forex Fibonacci signals (job #3959, paper only).

Independent of the unit tests from #3958: these check properties that would
silently invalidate the replay, namely look-ahead, determinism and trade
accounting, on a seeded random-walk series (no real data needed).
"""

import itertools
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forexbot"))

import fib_eval
from fib_signals import find_swings, generate_signals

PIP = 0.0001


def _walk(n, seed):
    rng = random.Random(seed)
    px, o, h, lo, c = 1.1, [], [], [], []
    for _ in range(n):
        op = px
        step = rng.gauss(0, 0.0012)
        cl = op + step
        o.append(op)
        c.append(cl)
        h.append(max(op, cl) + abs(rng.gauss(0, 0.0005)))
        lo.append(min(op, cl) - abs(rng.gauss(0, 0.0005)))
        px = cl
    return o, h, lo, c


def _sigs(o, h, lo, c, **kw):
    return generate_signals(o, h, lo, c, PIP, min_leg_pips=20, min_score=2, **kw)


def test_signals_exist_on_random_walk():
    assert len(_sigs(*_walk(3000, 1))) > 5


@pytest.mark.parametrize("seed", range(1, 9))
def test_no_lookahead_truncation_invariance(seed):
    o, h, lo, c = _walk(1500, seed)
    full = _sigs(o, h, lo, c)
    for cut in range(300, 1400, 50):
        part = _sigs(o[:cut], h[:cut], lo[:cut], c[:cut])
        assert [s for s in full if s.index < cut] == part


def test_raw_swings_stable_under_truncation():
    _, h, lo, _ = _walk(900, 7)
    full = find_swings(h, lo, 3, 3, merge=False)
    part = find_swings(h[:500], lo[:500], 3, 3, merge=False)
    assert part
    assert full[: len(part)] == part


def test_merged_swings_alternate():
    _, h, lo, _ = _walk(900, 7)
    kinds = [s.kind for s in find_swings(h, lo, 3, 3)]
    assert all(x != y for x, y in itertools.pairwise(kinds))


def test_signal_geometry_and_uniqueness():
    o, h, lo, c = _walk(3000, 4)
    sigs = _sigs(o, h, lo, c)
    legs = set()
    for s in sigs:
        assert s.side in (1, -1)
        assert 2 <= s.score <= 4
        if s.side == 1:
            assert s.stop < s.entry < s.leg_end < s.target
        else:
            assert s.target < s.leg_end < s.entry < s.stop
        key = (s.leg_start, s.leg_end)
        assert key not in legs  # one signal per leg
        legs.add(key)


def test_deterministic_and_trade_accounting():
    o, h, lo, c = _walk(3000, 5)
    candles = {"pairs": {"EUR_USD": {
        "times": [f"{i:05d}" for i in range(len(c))],
        "open": o, "high": h, "low": lo, "close": c}}}
    a = fib_eval.run(candles, n_random=20, min_score=2)
    b = fib_eval.run(candles, n_random=20, min_score=2)
    assert a == b
    sig = a["signal"]
    assert sig["trades"] == sum(a["exit_reasons"].values())
    assert sig["trades"] == sum(v["trades"] for v in a["by_score"].values())
    halves = a["walk_forward"]
    assert halves["first_half"]["trades"] + halves["second_half"]["trades"] == sig["trades"]
    assert 0.0 <= sig["win_rate"] <= 1.0
    assert 0.0 <= a["chance_baseline"]["p_value"] <= 1.0


def test_spread_only_hurts():
    o, h, lo, c = _walk(3000, 6)
    candles = {"pairs": {"EUR_USD": {
        "times": [f"{i:05d}" for i in range(len(c))],
        "open": o, "high": h, "low": lo, "close": c}}}
    free = fib_eval.run(candles, spread_pips=0.0, n_random=5, min_score=2)
    costly = fib_eval.run(candles, spread_pips=3.0, n_random=5, min_score=2)
    assert costly["signal"]["total_r"] < free["signal"]["total_r"]
