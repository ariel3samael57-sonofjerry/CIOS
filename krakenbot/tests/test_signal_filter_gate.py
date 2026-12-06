"""Job #2536: ET-hour + low-ATR emit gate (paper only)."""

import datetime as dt
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot import signal_filter as sf

UTC = dt.UTC


def utc(y, m, d, h, mi=0):
    return dt.datetime(y, m, d, h, mi, tzinfo=UTC)


@pytest.mark.parametrize("hour_utc,blocked", [
    (16, False),  # 11:00 EST
    (17, True),   # 12:00 EST
    (0, True),    # 19:00 EST (previous day)
    (1, False),   # 20:00 EST
])
def test_winter_hours_est(hour_utc, blocked):
    t = utc(2026, 12, 7, hour_utc)
    assert sf.hour_blocked(t) is blocked
    assert sf.filter_by_hour(t) is (not blocked)


def test_summer_uses_edt():
    # 16:00 UTC in July is 12:00 EDT (blocked); in January it is 11:00 EST.
    assert sf.hour_blocked(utc(2026, 7, 1, 16)) is True
    assert sf.hour_blocked(utc(2026, 1, 5, 16)) is False


def test_naive_is_utc():
    assert sf.hour_blocked(dt.datetime(2026, 12, 7, 17)) is True


def test_low_atr_blocks_outside_window():
    t = utc(2026, 12, 7, 15)  # 10:00 EST
    assert sf.should_emit(t, 0.004) is True
    assert sf.should_emit(t, 0.003) is True          # boundary passes
    assert sf.gate_reason(t, 0.0029) == sf.REASON_LOW_ATR
    assert sf.gate_reason(t, None) == sf.REASON_LOW_ATR
    assert sf.gate_reason(t, float("nan")) == sf.REASON_LOW_ATR


def test_hour_reason_wins():
    assert sf.gate_reason(utc(2026, 12, 7, 18), 0.01) == sf.REASON_HOUR


def test_custom_params():
    t = utc(2026, 12, 7, 18)  # 13:00 EST
    assert sf.should_emit(t, 0.002, blocked=(0, 0), min_atr_pct=0.001)
