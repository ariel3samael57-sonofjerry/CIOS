"""Tests for perception metrics + gate (job #878) and winner/loser analysis.
Stdlib only. Run: python3 test_perception.py"""

import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fx = _load("forexbot_evolve", "forexbot-evolve.py")
sd = _load("forexbot_self_dev", "forexbot-self-dev.py")

FAILS = 0


def check(label, cond):
    global FAILS
    if cond:
        print("PASS: %s" % label)
    else:
        print("FAIL: %s" % label)
        FAILS += 1


# --- perception metrics ---
m = fx._perception_metrics([10, -5, 20, -10, 5])
check("perception win_rate 60", m["win_rate"] == 60.0)
check("perception expectancy 4.0", m["expectancy_pips"] == 4.0)
check("perception PF 2.33", abs(m["profit_factor"] - 2.33) < 0.01)
check("perception trades 5", m["trades"] == 5)
m = fx._perception_metrics([])
check("perception empty -> zeros", m == {"win_rate": 0.0, "expectancy_pips": 0.0, "profit_factor": 0.0, "trades": 0})
m = fx._perception_metrics([-5, -10])
check("perception all losers", m["win_rate"] == 0.0 and m["expectancy_pips"] == -7.5 and m["profit_factor"] == 0.0)

# --- promotion gate: must beat on ALL FOUR axes ---
cur = {"pips_net": 100.0, "profit_factor": 1.3, "win_rate": 30.0, "expectancy_pips": 2.0}
best = {"pips_net": 200.0, "profit_factor": 1.5, "win_rate": 40.0, "expectancy_pips": 5.0}
check("gate passes when all four beat", fx._beats_current(best, cur) is True)
check("gate fails on pips", fx._beats_current(dict(best, pips_net=120.0), cur) is False)
check("gate fails on PF", fx._beats_current(dict(best, profit_factor=1.1), cur) is False)
check("gate fails on win rate", fx._beats_current(dict(best, win_rate=25.0), cur) is False)
check("gate fails on expectancy", fx._beats_current(dict(best, expectancy_pips=1.0), cur) is False)
check("gate fails on tie win rate", fx._beats_current(dict(best, win_rate=30.0), cur) is False)

# --- winner/loser analysis ---
def _trade(pair, win, pips_net, reason, hour, entry=1.1, stop=1.097):
    return {"pair": pair, "direction": 1, "entry": entry, "exit": entry + 0.01,
            "exit_time": "2026-12-01T%02d:05:00Z" % hour,
            "pips": pips_net, "pips_net": pips_net, "usd_net": pips_net * 10.0,
            "win": win, "exit_reason": reason, "stop": stop, "target": entry + 0.02}

# pair loser: EUR_USD 0/3 wins, -90 pips
trades = [_trade("EUR_USD", False, -30.0, "stop", 2),
          _trade("EUR_USD", False, -30.0, "stop", 3),
          _trade("EUR_USD", False, -30.0, "stop", 4),
          _trade("GBP_USD", True, 40.0, "target", 10)]
jobs = sd.analyze_closed_trades(trades, set())
ids = {j["id"] for j in jobs}
check("analysis flags losing pair", "fx-an-EUR_USD" in ids)
check("analysis flags stop dominance", "fx-an-stop" in ids)
# dedup: second call with the ids already seen queues nothing new
jobs2 = sd.analyze_closed_trades(trades, ids | {j["id"] for j in jobs})
check("analysis dedups", jobs2 == [])
# hour window: 3 trades exiting 00-05 UTC, 0 wins -> fx-an-hour-0 (already covered by EUR_USD stop trades at hours 2,3,4)
check("analysis flags dead hour window", "fx-an-hour-0" in ids)
# ATR regime: high-ATR losers vs low-ATR winners
trades_atr = []
for i in range(3):
    trades_atr.append(_trade("EUR_USD", True, 20.0, "target", 10, entry=1.10, stop=1.097))   # ATR 0.002 (low)
for i in range(3):
    trades_atr.append(_trade("GBP_USD", False, -25.0, "stop", 11, entry=1.30, stop=1.285))  # ATR 0.01 (high)
jobs_atr = sd.analyze_closed_trades(trades_atr, set())
check("analysis flags high-ATR regime", "fx-an-atr" in {j["id"] for j in jobs_atr})
# too few trades -> no jobs
check("analysis needs >=3 trades", sd.analyze_closed_trades(trades[:2], set()) == [])

print("FAILURES: %d" % FAILS)
sys.exit(0 if FAILS == 0 else 1)
