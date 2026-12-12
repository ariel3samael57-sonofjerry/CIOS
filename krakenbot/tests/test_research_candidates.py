"""Job #2535: research candidate generation drops the 4 weakest flags."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot import research as r


def test_excluded_set():
    assert r.EXCLUDED_CANDIDATE_FLAGS == {"macd", "ema_cross", "rvol", "momentum"}


def test_candidate_flags_normalises_and_filters():
    flags = ["flag:macd", "RSI", "flag:rsi", " ema_cross ", "breakout",
             "flag:RVOL", "momentum", "bbands", ""]
    assert r.candidate_flags(flags) == ["rsi", "breakout", "bbands"]


def test_generate_candidates_ranks_and_skips():
    stats = {
        "flag:macd": {"trades": 169, "win_rate": 0.25, "pnl": -4.4},
        "flag:rsi": {"trades": 120, "win_rate": 0.41, "pnl": 2.0},
        "flag:breakout": {"trades": 90, "win_rate": 0.41, "pnl": 3.5},
        "flag:bbands": {"trades": 10, "win_rate": 0.9, "pnl": 9.0},  # too few
        "flag:momentum": {"trades": 78, "win_rate": 0.9, "pnl": 9.0},  # excluded
        "flag:atr": {"trades": 60, "win_rate": 0.30, "pnl": -1.0},
    }
    assert r.generate_candidates(stats) == ["breakout", "rsi", "atr"]
    assert r.generate_candidates(stats, excluded=frozenset())[0] == "momentum"
    assert "bbands" in r.generate_candidates(stats, min_trades=5)
