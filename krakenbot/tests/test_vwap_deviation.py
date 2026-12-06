"""Tests for krakenbot/indicators/vwap_deviation.py (job #2702, paper only)."""

import math

import pytest

from krakenbot.indicators.vwap_deviation import (
    deviation_zscore,
    feature_vector,
    mean_reversion_signal,
    rolling_vwap,
    typical_prices_from_ohlc,
    vwap_deviation,
)


def _brute_vwap(p, q, w, i):
    ps, qs = p[i - w + 1:i + 1], q[i - w + 1:i + 1]
    return sum(a * b for a, b in zip(ps, qs)) / sum(qs)


def test_rolling_vwap_matches_brute_force():
    p = [100 + math.sin(i / 3) * 5 for i in range(60)]
    q = [1 + (i % 7) for i in range(60)]
    out = rolling_vwap(p, q, 10)
    assert out[:9] == [None] * 9
    for i in range(9, 60):
        assert out[i] == pytest.approx(_brute_vwap(p, q, 10, i), rel=1e-12)


def test_window_one_is_price():
    p = [10.0, 11.0, 12.5]
    assert rolling_vwap(p, [1, 2, 3], 1) == pytest.approx(p)
    assert vwap_deviation(p, [1, 2, 3], 1) == pytest.approx([0.0, 0.0, 0.0])


def test_zero_volume_window_is_none():
    assert rolling_vwap([1, 2, 3], [0, 0, 5], 2) == [None, None, pytest.approx(3.0)]


def test_deviation_sign_and_value():
    # VWAP of (100x1, 100x1, 110x2) = 105; price 110 -> +4.7619 %.
    dev = vwap_deviation([100, 100, 110], [1, 1, 2], 3)
    assert dev[:2] == [None, None]
    assert dev[2] == pytest.approx((110 - 105) / 105)


def test_zscore_basic_and_flat():
    z = deviation_zscore([None, 1.0, 2.0, 3.0], 3)
    assert z[:3] == [None, None, None]
    assert z[3] == pytest.approx((3 - 2) / math.sqrt(2 / 3))
    assert deviation_zscore([0.5] * 4, 2)[1:] == [0.0, 0.0, 0.0]


def test_signal_thresholds():
    assert mean_reversion_signal(None) == 0
    assert mean_reversion_signal(-2.5) == 1
    assert mean_reversion_signal(2.0) == -1
    assert mean_reversion_signal(1.99) == 0
    with pytest.raises(ValueError):
        mean_reversion_signal(1.0, entry_z=0)


def test_input_validation():
    with pytest.raises(ValueError):
        rolling_vwap([1, 2], [1], 1)
    with pytest.raises(ValueError):
        rolling_vwap([1], [1], 0)
    with pytest.raises(ValueError):
        rolling_vwap([1], [-1], 1)
    with pytest.raises(ValueError):
        deviation_zscore([1.0], 1)


def test_ohlc_rows_and_feature_vector():
    rows = [[i, 0, 101 + i, 99 + i, 100 + i, 0, 2.0, 1] for i in range(30)]
    p, q = typical_prices_from_ohlc(rows)
    assert p[0] == pytest.approx(100.0) and q[0] == 2.0
    fv = feature_vector(p, q, window=5, z_window=5)
    assert set(fv) == {"vwap", "vwap_dev", "vwap_dev_z", "vwap_dev_signal"}
    assert all(len(v) == 30 for v in fv.values())
    # Steady uptrend: price sits above its trailing VWAP; |z| stays < 2 -> 0.
    assert all(d > 0 for d in fv["vwap_dev"][4:])
    assert set(fv["vwap_dev_signal"]) == {0}


def test_spike_triggers_short_signal():
    p = [100.0] * 40 + [100.0 + 0.01 * (i % 2) for i in range(20)] + [110.0]
    q = [1.0] * len(p)
    fv = feature_vector(p, q, window=10, z_window=20, entry_z=2.0)
    assert fv["vwap_dev_signal"][-1] == -1
