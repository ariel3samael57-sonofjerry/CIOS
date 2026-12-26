"""Forex stock-arm tests: sizing, corr guard, expectancy, exits, guards.

Script-style like the other forexbot tests: python3 test_stock_loop.py
"""

import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/root/cios/stocks")
sys.path.insert(0, "/root/cios")

import stock_loop as sl


def _state():
    return {"cash": 100000.0, "start_cash": 100000.0, "positions": {},
            "last_exit": {}, "pair_rets": {}, "pair_last_exit": {},
            "trades": 0, "wins": 0, "realized": 0.0, "fees": 0.0}


def _cfg():
    return dict(sl.DEFAULT_CFG)


def test_open_position_risk_sizing():
    cfg = _cfg()
    # Narrow ATR (~1%): 1% risk sizing implies ~66% notional, so the
    # 20% notional cap binds and realized risk lands below 1%.
    st = _state()
    closes = [100.0 + i * 0.05 for i in range(60)]
    highs = [c * 1.005 for c in closes]
    lows = [c * 0.995 for c in closes]
    ok, why = sl.open_position(st, "AAPLxUSD", closes[-1], highs, lows,
                               closes, cfg, {"AAPLxUSD": closes[-1]}, {})
    assert ok, why
    pos = st["positions"]["AAPLxUSD"]
    assert pos["shares"] * pos["entry"] <= 20000.0 + 1.0
    risk_usd = pos["shares"] * (pos["entry"] - pos["stop"])
    assert risk_usd <= 1000.0, risk_usd
    assert pos["target"] > pos["entry"] > pos["stop"]
    assert st["cash"] < 100000.0
    # Wide ATR (~6%): risk sizing binds below the notional cap -> ~1% risk.
    st2 = _state()
    closes2 = [100.0] * 60
    highs2 = [103.0] * 60
    lows2 = [97.0] * 60
    ok, why = sl.open_position(st2, "AAPLxUSD", 100.0, highs2, lows2,
                               closes2, cfg, {"AAPLxUSD": 100.0}, {})
    assert ok, why
    pos2 = st2["positions"]["AAPLxUSD"]
    risk2 = pos2["shares"] * (pos2["entry"] - pos2["stop"])
    assert abs(risk2 - 1000.0) < 60.0, risk2


def test_correlation_guard_across_fx_and_stocks():
    st = _state()
    cfg = _cfg()  # cap 4 same-direction USD
    # 3 FX short-USD positions (long EUR_USD etc.) + 1 stock long = 4 -> blocked
    fx = {"EUR_USD": {"direction": 1}, "GBP_USD": {"direction": 1},
          "AUD_USD": {"direction": 1}}
    st["positions"]["NVDAxUSD"] = {"direction": 1, "entry": 100.0,
                                   "shares": 10.0, "cost": 1000.0}
    ok, why = sl.correlation_guard_ok(st, fx, cfg)
    assert not ok and why == "corr_usd_cap", why
    # FX long-USD positions do not count against stock longs
    fx_long_usd = {"USD_JPY": {"direction": 1}, "USD_CHF": {"direction": 1}}
    ok, _ = sl.correlation_guard_ok(st, fx_long_usd, cfg)
    assert ok
    # stock position cap
    st["positions"] = {("P%dxUSD" % i): {"direction": 1} for i in range(5)}
    ok, why = sl.correlation_guard_ok(st, {}, cfg)
    assert not ok and why == "max_stock_positions"


def test_expectancy_gate():
    st = _state()
    cfg = _cfg()
    now = time.time()
    st["pair_rets"]["AAPLxUSD"] = [-0.01, -0.02, -0.005]
    st["pair_last_exit"]["AAPLxUSD"] = now
    assert sl.expectancy_ok(st, "AAPLxUSD", cfg, now=now) is False
    # too few exits -> allowed
    st["pair_rets"]["TSLAxUSD"] = [-0.05]
    assert sl.expectancy_ok(st, "TSLAxUSD", cfg, now=now) is True
    # cooldown probe after 7 days clears stale returns
    later = now + 8 * 86400
    assert sl.expectancy_ok(st, "AAPLxUSD", cfg, now=later) is True
    assert st["pair_rets"]["AAPLxUSD"] == []


def test_close_position_accounting():
    st = _state()
    closes = [100.0] * 60
    highs = [101.0] * 60
    lows = [99.0] * 60
    ok, _ = sl.open_position(st, "AAPLxUSD", 100.0, highs, lows, closes,
                             _cfg(), {"AAPLxUSD": 100.0}, {})
    assert ok
    cash_after_open = st["cash"]
    rec = sl.close_position(st, "AAPLxUSD", 110.0, "target", 0.001)
    assert rec["win"] is True and rec["usd_net"] > 0
    assert st["cash"] > cash_after_open
    assert st["trades"] == 1 and st["wins"] == 1
    assert st["pair_rets"]["AAPLxUSD"], "net return recorded for expectancy"
    assert "AAPLxUSD" not in st["positions"]


def test_check_exit():
    pos = {"stop": 95.0, "target": 110.0}
    assert sl.check_exit(pos, 94.0) == "stop"
    assert sl.check_exit(pos, 111.0) == "target"
    assert sl.check_exit(pos, 100.0) is None
    assert sl.check_exit({}, 100.0) is None


def test_reentry_blocked_until_reset():
    st = _state()
    st["last_exit"]["AAPLxUSD"] = {"direction": 1, "reason": "stop",
                                   "time": sl.now_iso()}
    assert sl._reentry_blocked(st, "AAPLxUSD") is True
    st["signal_reset_ts"] = {"AAPLxUSD": time.time() + 60}
    assert sl._reentry_blocked(st, "AAPLxUSD") is False
    st["last_exit"]["AAPLxUSD"]["reason"] = "signal_exit"
    assert sl._reentry_blocked(st, "AAPLxUSD") is False


def test_guard_no_order_path():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "stock_loop.py")).read()
    assert "PaperGuard().check()" in src
    for bad in ("AddOrder", "orders", "private("):
        assert bad not in src, bad


def test_equity_of():
    st = _state()
    st["cash"] = 90000.0
    st["positions"]["AAPLxUSD"] = {"shares": 100.0, "entry": 100.0,
                                   "cost": 10000.0, "mark": 100.0}
    assert sl.equity_of(st, {"AAPLxUSD": 110.0}) == 101000.0


if __name__ == "__main__":
    fns = [(k, v) for k, v in sorted(globals().items())
           if k.startswith("test_") and callable(v)]
    ok = True
    for name, fn in fns:
        try:
            fn()
            print("PASS", name)
        except Exception as e:
            print("FAIL", name, e)
            ok = False
    print("ALL PASS" if ok else "SOME FAILED")
    sys.exit(0 if ok else 1)
