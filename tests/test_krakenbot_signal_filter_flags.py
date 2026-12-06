"""Job #2008: krakenbot.signal_filter.filter_signals drops low-precision flags."""

import datetime
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kb_signal_filter", ROOT / "krakenbot" / "signal_filter.py")
sf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sf)


def test_drops_the_three_low_precision_flags():
    sigs = [{"flag": f, "id": i} for i, f in enumerate(["macd", "rsi", "rvol", "ema_cross", "breakout"])]
    kept = sf.filter_signals(sigs)
    assert [s["flag"] for s in kept] == ["rsi", "breakout"]
    assert len(sigs) == 5  # input untouched


def test_case_insensitive_and_missing_flag_kept():
    sigs = [{"flag": "MACD"}, {"flag": "Ema_Cross"}, {}, {"flag": None}, {"flag": 3}]
    assert sf.filter_signals(sigs) == [{}, {"flag": None}, {"flag": 3}]


def test_custom_drop_set_and_existing_hour_filter_untouched():
    assert sf.filter_signals([{"flag": "macd"}], drop=()) == [{"flag": "macd"}]
    assert sf.LOW_PRECISION_FLAGS == {"macd", "rvol", "ema_cross"}
    assert sf.filter_by_hour(datetime.datetime(2026, 12, 6, 14, 0)) is True  # 09:00 ET
