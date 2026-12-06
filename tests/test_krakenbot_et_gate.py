"""Job #2013: ET-hour regime gate in krakenbot/decision.py (paper only)."""

import importlib.util
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kb_decision", ROOT / "krakenbot" / "decision.py")
dec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dec)
ET = ZoneInfo("America/New_York")


def et(y, mo, d, h, mi=0):
    return datetime(y, mo, d, h, mi, tzinfo=ET)


def test_blocked_window_is_12_to_20_et():
    for h in range(24):
        assert dec.et_hour_blocked(et(2026, 12, 6, h)) == (12 <= h < 20), h
    assert not dec.et_hour_blocked(et(2026, 12, 6, 11, 59))
    assert dec.et_hour_blocked(et(2026, 12, 6, 19, 59))
    assert not dec.et_hour_blocked(et(2026, 12, 6, 20, 0))


def test_dst_aware_utc_inputs():
    # 17:00 UTC is 12:00 EST (winter, blocked) and 13:00 EDT (summer, blocked);
    # 16:30 UTC is 11:30 EST (open) but 12:30 EDT (blocked).
    assert dec.et_hour_blocked(datetime(2026, 1, 15, 17, 0, tzinfo=UTC))
    assert not dec.et_hour_blocked(datetime(2026, 1, 15, 16, 30, tzinfo=UTC))
    assert dec.et_hour_blocked(datetime(2026, 7, 15, 16, 30, tzinfo=UTC))
    # A naive datetime is treated as UTC.
    assert dec.hour_et(datetime(2026, 1, 15, 17, 0)) == 12


def test_should_trade_respects_gate_and_regime():
    open_t = et(2026, 12, 6, 9)
    shut_t = et(2026, 12, 6, 14)
    assert dec.should_trade("trend", 0.9, now=open_t) is True
    assert dec.should_trade("trend", 0.9, now=shut_t) is False
    assert dec.should_trade("low_liquidity", 0.9, now=open_t) is False
    assert dec.should_trade("high_vol", 0.6, now=open_t) is False
    assert dec.should_trade("high_vol", 0.7, now=open_t) is True


def test_full_day_sweep_counts():
    start = et(2026, 3, 8, 0)  # US DST starts this day; zoneinfo handles the gap
    blocked = sum(dec.et_hour_blocked(start + timedelta(hours=i)) for i in range(24))
    assert blocked == 8


def test_module_is_importable_without_corrupt_inserts():
    src = (ROOT / "krakenbot" / "decision.py").read_text()
    assert "[12,16) or [16,20)" not in src
    assert "def decide_entry(hour_et" not in src
