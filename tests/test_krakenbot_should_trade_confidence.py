"""should_trade() confidence floor actually filters (repo copy, paper only).

Before this fix the last line was `return confidence >= confidence`, so any
confidence passed in normal regimes.
"""

import importlib.util
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kb_decision_conf", ROOT / "krakenbot" / "decision.py")
dec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dec)
OPEN = datetime(2026, 12, 7, 9, 0, tzinfo=ZoneInfo("America/New_York"))  # outside ET gate


def test_low_confidence_is_now_rejected():
    for regime in ("trend", "range"):
        assert dec.should_trade(regime, 0.0, now=OPEN) is False
        assert dec.should_trade(regime, 0.59, now=OPEN) is False
        assert dec.should_trade(regime, 0.6, now=OPEN) is True
        assert dec.should_trade(regime, 1.0, now=OPEN) is True


def test_default_confidence_does_not_pass_by_itself():
    # The 0.5 default argument is below the 0.6 floor.
    assert dec.should_trade("trend", now=OPEN) is False


def test_threshold_is_configurable_and_high_vol_stays_stricter():
    assert dec.MIN_TRADE_CONFIDENCE == 0.6
    assert dec.should_trade("trend", 0.55, now=OPEN, min_confidence=0.5) is True
    assert dec.should_trade("high_vol", 0.69, now=OPEN, min_confidence=0.5) is False
    assert dec.should_trade("high_vol", 0.7, now=OPEN) is True
    assert dec.should_trade("high_vol", 0.75, now=OPEN, min_confidence=0.8) is False


def test_other_gates_unchanged():
    assert dec.should_trade("low_liquidity", 1.0, now=OPEN) is False
    shut = datetime(2026, 12, 7, 13, 0, tzinfo=ZoneInfo("America/New_York"))
    assert dec.should_trade("trend", 1.0, now=shut) is False
