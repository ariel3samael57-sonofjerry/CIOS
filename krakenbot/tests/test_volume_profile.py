"""Tests for krakenbot/indicators/volume_profile.py (job #2716, paper only)."""

import pytest

from krakenbot.indicators.volume_profile import (
    DAY_SECONDS,
    build_bins,
    prior_session_levels,
    session_profiles,
    session_start,
    value_area,
)


def bar(t, low, high, vol):
    return [t, low, high, low, (low + high) / 2, 0.0, vol, 1]


def test_session_start_day_and_offset():
    assert session_start(0) == 0
    assert session_start(DAY_SECONDS - 1) == 0
    assert session_start(DAY_SECONDS) == DAY_SECONDS
    # Sessions starting at 08:00 UTC.
    off = 8 * 3600
    assert session_start(7 * 3600, offset_seconds=off) == off - DAY_SECONDS
    assert session_start(9 * 3600, offset_seconds=off) == off
    with pytest.raises(ValueError):
        session_start(0, session_seconds=0)


def test_build_bins_spreads_volume():
    bins = build_bins([bar(0, 100.0, 102.9, 3.0)], 1.0)
    assert bins == {100: 1.0, 101: 1.0, 102: 1.0}
    assert build_bins([bar(0, 100, 101, 0.0)], 1.0) == {}
    with pytest.raises(ValueError):
        build_bins([bar(0, 100, 101, 1)], 0)
    with pytest.raises(ValueError):
        build_bins([[0, 0, 99, 100, 0, 0, 1, 1]], 1.0)  # high < low
    with pytest.raises(ValueError):
        build_bins([bar(0, 100, 101, -1)], 1.0)


def test_value_area_hand_example():
    # Volumes by bin: 0:1 1:2 2:10 3:5 4:1 5:1 -> total 20, 70 % = 14.
    bins = {0: 1.0, 1: 2.0, 2: 10.0, 3: 5.0, 4: 1.0, 5: 1.0}
    # POC 2 (10); up 5 > down 2 -> 15 >= 14, stop.
    assert value_area(bins) == (2, 2, 3)
    assert value_area(bins, 1.0) == (2, 0, 5)


def test_value_area_ties():
    # POC tie -> lower bin; neighbour tie -> extend upward first.
    bins = {0: 1.0, 1: 4.0, 2: 1.0, 3: 4.0}
    poc, lo, hi = value_area(bins, 0.5)
    assert poc == 1
    assert (lo, hi) == (1, 2)


def test_value_area_gap_in_bins():
    bins = {0: 5.0, 3: 5.0}
    assert value_area(bins, 1.0) == (0, 0, 3)
    with pytest.raises(ValueError):
        value_area({})
    with pytest.raises(ValueError):
        value_area(bins, 0)


def test_session_profiles_two_days():
    rows = [bar(3600, 100, 100.5, 10), bar(7200, 101, 101.5, 1),
            bar(DAY_SECONDS + 60, 200, 200.5, 2), bar(DAY_SECONDS + 120, 201, 201.5, 8)]
    profs = session_profiles(rows, 1.0)
    assert [p.session_start for p in profs] == [0, DAY_SECONDS]
    a, b = profs
    assert a.poc == 100.5 and a.total_volume == pytest.approx(11)
    assert b.poc == 201.5
    assert (b.val, b.vah) == (201.5, 201.5)  # 8/10 >= 70 %
    assert b.position(205) == 1 and b.position(195) == -1 and b.position(201.4) == 0


def test_prior_session_levels_no_lookahead():
    rows = [bar(3600, 100, 100.5, 10), bar(DAY_SECONDS + 60, 200, 200.5, 2),
            bar(2 * DAY_SECONDS + 60, 300, 300.5, 2)]
    lv = prior_session_levels(rows, 1.0)
    assert lv[0] is None
    assert lv[1] == (100.5, 100.5, 100.5)
    assert lv[2] == (200.5, 200.5, 200.5)
