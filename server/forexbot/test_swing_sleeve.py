"""Tests for swing sleeve wiring (#17078). Paper-only, executed=false."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import swing_sleeve as sw


def trending(n=200, step=0.001):
    close = [1.0 + step * i for i in range(n)]
    return {"open": close[:], "close": close[:],
            "high": [c + 0.0005 for c in close],
            "low": [c - 0.0005 for c in close]}


def flat(n=200):
    close = [1.0 + (0.0001 if i % 2 else -0.0001) for i in range(n)]
    return {"open": close[:], "close": close[:],
            "high": [c + 0.0002 for c in close],
            "low": [c - 0.0002 for c in close]}


def test_high_adx_breakout_signals_long():
    ohlc = trending()
    sig, adx, atr = sw.signal_at(ohlc, len(ohlc["close"]) - 1)
    assert sig == 1 and adx >= sw.ADX_MIN and atr > 0


def test_flat_market_no_signal():
    ohlc = flat()
    sig, adx, _ = sw.signal_at(ohlc, len(ohlc["close"]) - 1)
    assert sig == 0


def test_exit_stop_before_target_and_time():
    pos = {"direction": 1, "entry": 1.10, "stop": 1.09,
           "target": 1.12, "atr": 0.0067, "bars_held": 1}
    both = {"open": 1.10, "high": 1.13, "low": 1.08, "close": 1.11}
    assert sw.exit_check(pos, both) == (1.09, "stop")
    pos["bars_held"] = sw.MAX_HOLD_BARS
    calm = {"open": 1.10, "high": 1.105, "low": 1.095, "close": 1.102}
    assert sw.exit_check(pos, calm) == (1.102, "time")


def test_pnl_r_charges_spread():
    pos = {"direction": 1, "entry": 1.10, "atr": 0.01}
    r, usd = sw.pnl_r("EUR_USD", pos, 1.13, {"EUR_USD": 1.3})
    # gross 0.03/0.015=2R minus spread 0.00013/0.015
    assert abs(r - (2.0 - 0.00013 / 0.015)) < 1e-9
    assert abs(usd - r * 20.0) < 1e-9


def test_holiday_guard_dates():
    assert "2026-12-25" in sw.CLOSED_ET
    assert "2027-01-01" in sw.CLOSED_ET
    assert "2026-12-31" not in sw.CLOSED_ET


def test_no_live_order_path():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "swing_sleeve.py")).read()
    assert "executed" in src and "False" in src
    for banned in ("method='POST'", 'method="POST"', "/orders",
                   "place_order", "create_order"):
        assert banned not in src
