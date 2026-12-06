"""Unit tests for krakenbot/paper_slippage.py (job #2731, paper only)."""

import pytest

from krakenbot.paper_slippage import (
    calculate_conservative_slippage,
    is_slippage_acceptable,
)


def test_slippage_below_cap_is_raw_difference():
    assert calculate_conservative_slippage(100.0, 100.05) == pytest.approx(0.05)


def test_slippage_is_symmetric_and_non_negative():
    up = calculate_conservative_slippage(100.0, 100.05)
    down = calculate_conservative_slippage(100.0, 99.95)
    assert up == pytest.approx(down)
    assert down >= 0


def test_slippage_capped_at_pct_of_order_price():
    # 0.1 % of 100 = 0.1; a 2.0 move is capped.
    assert calculate_conservative_slippage(100.0, 102.0) == pytest.approx(0.1)
    assert calculate_conservative_slippage(100.0, 98.0, max_slippage_pct=0.005) == pytest.approx(0.5)


def test_zero_slippage():
    assert calculate_conservative_slippage(250.0, 250.0) == 0.0
    assert is_slippage_acceptable(250.0, 250.0)


def test_acceptable_below_and_rejected_above_threshold():
    assert is_slippage_acceptable(100.0, 100.05)
    assert not is_slippage_acceptable(100.0, 100.5)
    assert not is_slippage_acceptable(100.0, 99.0)


def test_fill_exactly_at_threshold_is_acceptable():
    # 0.25 % of 1000 = 2.5, exactly representable in binary floating point.
    assert is_slippage_acceptable(1000.0, 1002.5, max_slippage_pct=0.0025)
    assert is_slippage_acceptable(1000.0, 997.5, max_slippage_pct=0.0025)


def test_custom_threshold():
    assert is_slippage_acceptable(100.0, 100.4, max_slippage_pct=0.005)
    assert not is_slippage_acceptable(100.0, 100.6, max_slippage_pct=0.005)
