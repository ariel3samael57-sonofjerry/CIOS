"""Job #2576: Bollinger Band squeeze detector (paper only)."""

import math
import pathlib
import random
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot.indicators import bb_squeeze as bb


def synth(n_quiet_start=150, n_quiet=60, n_breakout=30, seed=1):
    """Noisy series, then a tight range, then an upward breakout."""
    rng = random.Random(seed)
    closes, highs, lows = [], [], []
    p = 100.0
    for i in range(n_quiet_start + n_quiet + n_breakout):
        if i < n_quiet_start:
            step, spread = rng.gauss(0, 1.5), 1.5
        elif i < n_quiet_start + n_quiet:
            step, spread = rng.gauss(0, 0.05), 0.1
            p += (100.0 - p) * 0.2
        else:
            step, spread = 1.5, 1.0
        p += step
        closes.append(p)
        highs.append(p + spread)
        lows.append(p - spread)
    return highs, lows, closes


def test_bollinger_known_values():
    mid, up, lo = bb.bollinger([1, 2, 3, 4, 5], period=5, num_std=2)
    assert mid[:4] == [None] * 4
    sd = math.sqrt(2.0)
    assert mid[4] == pytest.approx(3.0)
    assert up[4] == pytest.approx(3 + 2 * sd)
    assert lo[4] == pytest.approx(3 - 2 * sd)


def test_ema_and_atr_warmup():
    e = bb.ema([1, 2, 3, 4], 3)
    assert e[:2] == [None, None]
    assert e[2] == pytest.approx(2.0)
    assert e[3] == pytest.approx(3.0)
    a = bb.atr([2, 3, 4], [1, 2, 3], [1.5, 2.5, 3.5], period=2)
    assert a[0] is None
    assert a[1] == pytest.approx(1.25)  # mean of TR 1.0 and 1.5


def test_squeeze_found_in_quiet_range_and_fires_up():
    h, lo, c = synth()
    bars = bb.detect_squeeze(h, lo, c)
    quiet = [b.squeeze for b in bars[175:210]]
    noisy = [b.squeeze for b in bars[120:150]]
    assert all(quiet)
    assert not any(noisy)
    fires = [b for b in bars if b.fire]
    assert fires
    assert fires[0].index >= 210
    assert fires[0].fire == 1


def test_frozen_threshold_holds_long_squeeze():
    h, lo, c = synth()
    off = bb.detect_squeeze(h, lo, c, bb.SqueezeConfig(mode="bandwidth", release_tol=0.0))
    on = bb.detect_squeeze(h, lo, c, bb.SqueezeConfig(mode="bandwidth"))
    assert sum(b.squeeze for b in on[160:215]) >= sum(b.squeeze for b in off[160:215])
    assert not any(b.fire for b in on[160:210])


def test_no_squeeze_before_lookback_is_full():
    h, lo, c = synth()
    bars = bb.detect_squeeze(h, lo, c, bb.SqueezeConfig(mode="bandwidth"))
    # bandwidth needs period-1 + lookback bars before it can flag
    assert not any(b.squeeze for b in bars[: 19 + 119])


def test_modes_are_consistent():
    h, lo, c = synth(seed=4)
    by = {m: bb.detect_squeeze(h, lo, c, bb.SqueezeConfig(mode=m)) for m in ("bandwidth", "keltner", "both", "either")}
    for i in range(len(c)):
        a, k = by["bandwidth"][i].squeeze, by["keltner"][i].squeeze
        assert by["both"][i].squeeze == (a and k)
        assert by["either"][i].squeeze == (a or k)


def test_validation():
    with pytest.raises(ValueError):
        bb.SqueezeConfig(pct=1.5)
    with pytest.raises(ValueError):
        bb.SqueezeConfig(mode="nope")
    with pytest.raises(ValueError):
        bb.detect_squeeze([1, 2], [1], [1, 2])
    with pytest.raises(ValueError):
        bb.bollinger([1.0, float("inf")], 2)
