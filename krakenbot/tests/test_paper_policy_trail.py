"""Job #909: trailing stop widened 50% to cut noise exits (paper only)."""

import pathlib
import random
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot import paper_policy as pp

OLD = dict(pp.DEFAULTS, trail=pp.PREVIOUS_TRAIL, trail_atr_mult=pp.PREVIOUS_TRAIL_ATR_MULT)


def test_trail_is_50pct_wider():
    assert pp.DEFAULTS["trail"] == pytest.approx(1.5 * pp.PREVIOUS_TRAIL)
    assert pp.DEFAULTS["trail_atr_mult"] == pytest.approx(1.5)


def test_not_armed_holds():
    # +0.5% peak is below min_net + arm_buffer (0.6%): no trail exit
    assert pp.exit_reason(100, 100.5, 100.0) is None


def test_catastrophic_stop_always_active():
    assert pp.exit_reason(100, 110, 96.9) == "catastrophic_stop"


def test_trail_exit_after_arming():
    # peak +2%; 0.6% pullback from peak -> exit, 0.5% -> hold
    assert pp.exit_reason(100, 102, 102 * (1 - 0.0061)) == "trail_profit"
    assert pp.exit_reason(100, 102, 102 * (1 - 0.005)) is None


def test_trail_exit_needs_min_net():
    # armed at +0.7% peak, but a 0.6% pullback leaves only ~+0.1%: hold
    assert pp.exit_reason(100, 100.7, 100.0) is None


def test_atr_widens_trail():
    assert pp.trail_distance(pp.DEFAULTS, 0.01) == pytest.approx(0.015)
    assert pp.trail_distance(pp.DEFAULTS, 0.001) == pytest.approx(0.006)
    assert pp.trail_distance(pp.DEFAULTS, float("nan")) == pytest.approx(0.006)


def test_wider_trail_fewer_noise_exits():
    # Noisy uptrend: +0.05% drift per bar, 0.25% noise. The wider trail
    # should exit on noise less often and later than the old one.
    rng = random.Random(909)
    old_exits = new_exits = 0
    old_len = new_len = 0
    for _ in range(200):
        px = [100.0]
        for _ in range(300):
            px.append(px[-1] * (1 + 0.0005 + rng.gauss(0, 0.0025)))
        i_old, r_old = pp.simulate(px, OLD)
        i_new, r_new = pp.simulate(px, pp.DEFAULTS)
        old_exits += r_old == "trail_profit"
        new_exits += r_new == "trail_profit"
        old_len += i_old or len(px)
        new_len += i_new or len(px)
    assert new_exits <= old_exits
    assert new_len > old_len


def test_bad_prices():
    with pytest.raises(ValueError):
        pp.exit_reason(0, 1, 1)
