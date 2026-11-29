"""Stop-loss rules for paper trading simulations (queue #556)."""

import pytest

from cios_finance.risk.stop_loss import (
    StopLoss,
    atr_stop,
    fixed_stop,
    should_exit,
    trailing_stop,
)


def test_fixed_stop_long_and_short():
    assert fixed_stop(100, 0.02) == pytest.approx(98.0)
    assert fixed_stop(100, 0.02, "short") == pytest.approx(102.0)
    with pytest.raises(ValueError):
        fixed_stop(0, 0.02)
    with pytest.raises(ValueError):
        fixed_stop(100, 0)
    with pytest.raises(ValueError):
        fixed_stop(100, 0.02, "sideways")


def test_atr_stop():
    assert atr_stop(100, 1.5, 2.0) == pytest.approx(97.0)
    assert atr_stop(100, 1.5, 2.0, "short") == pytest.approx(103.0)
    with pytest.raises(ValueError):
        atr_stop(100, 0)


def test_trailing_stop_only_ratchets_favourably():
    # Long: trail from the peak once the peak beats entry.
    assert trailing_stop(100, 100, 0.02) == pytest.approx(98.0)
    assert trailing_stop(100, 110, 0.02) == pytest.approx(107.8)
    # A lower peak than entry cannot loosen the stop below the entry trail.
    assert trailing_stop(100, 99, 0.02) == pytest.approx(98.0)
    # Short mirrors: stop is the min of the entry/short-peak trails.
    assert trailing_stop(100, 90, 0.02, "short") == pytest.approx(91.8)


def test_should_exit_tightest_stop_governs():
    assert should_exit(100, 97, fixed_pct=0.02) == (True, "fixed_stop")
    assert should_exit(100, 99, fixed_pct=0.02) == (False, "")
    # ATR stop (99) is tighter than the fixed stop (98) here, so it governs.
    assert should_exit(100, 98.5, fixed_pct=0.02, atr=0.5) == (True, "atr_stop")
    assert should_exit(100, 98.5, fixed_pct=0.02, atr=0.5, side="short") == (False, "")
    assert should_exit(100, 103, fixed_pct=0.02, side="short") == (True, "fixed_stop")
    assert should_exit(100, 99) == (False, "")


def test_stop_loss_trailing_lifecycle():
    sl = StopLoss(100, trail_pct=0.02)
    assert sl.update(105) == (False, "")
    assert sl.current_stop() == pytest.approx(102.9)  # trails the 105 peak
    assert sl.update(103) == (False, "")  # above the 102.9 stop
    assert sl.update(102.8) == (True, "trailing_stop")  # below the 102.9 stop
    # The stop never moves down for a long after the peak is set.
    sl2 = StopLoss(100, trail_pct=0.02)
    sl2.update(110)
    assert sl2.current_stop() == pytest.approx(107.8)
    sl2.update(105)
    assert sl2.current_stop() == pytest.approx(107.8)


def test_stop_loss_max_hold():
    sl = StopLoss(100, fixed_pct=0.05, max_hold_s=3600, entry_ts=1000)
    assert sl.update(101, ts=2000) == (False, "")
    assert sl.update(101, ts=4601) == (True, "max_hold")


def test_stop_loss_rejects_bad_inputs():
    with pytest.raises(ValueError):
        StopLoss(0)
    with pytest.raises(ValueError):
        StopLoss(100, side="sideways")
    with pytest.raises(ValueError):
        StopLoss(100).update(0)
