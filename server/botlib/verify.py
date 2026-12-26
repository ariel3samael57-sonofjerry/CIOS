"""Verification script for botlib (run on the server).

Checks, in order:
 1. whether the real forex candle cache is usable;
 2. backtester vs the REAL forex evaluator (forexbot-evolve.evaluate,
    imported) on shared synthetic closes — must agree exactly;
 3. overfit rejection via validate_strategy (prints the reasons);
 4. H4 EMA validation verdict — on real candles when available, else an
    honest synthetic-data smoke test clearly labelled as such.

Usage:  python3 verify.py        (from /root/cios/botlib)
"""

import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))  # parent of the botlib package dir

import importlib

# NB: `botlib.backtest` is the backtest *function* (exported in __init__),
# so import the module explicitly.
bt_mod = importlib.import_module("botlib.backtest")
from botlib import strategies as strat
from botlib import validate as val

FOREX = "/root/cios/forexbot"
CACHE = os.path.join(FOREX, "state", "candles-cache.json")
REF = os.path.join(FOREX, "backtest-strategy.json")

PAIRS = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF",
         "AUD_USD", "USD_CAD", "NZD_USD"]
STARTS = [1.10, 150.0, 1.27, 0.88, 0.65, 1.36, 0.60]


def pip(pair):
    return 0.01 if pair.endswith("_JPY") else 0.0001


def random_walk(n, seed, start, vol=0.004):
    rng = random.Random(seed)
    out = [start]
    for _ in range(n - 1):
        out.append(out[-1] * math.exp(rng.gauss(0, vol)))
    return out


def make_ohlc(closes):
    return {"open": list(closes), "high": [c + 0.0002 for c in closes],
            "low": [c - 0.0002 for c in closes],
            "close": list(closes), "volume": [100.0] * len(closes)}


def main():
    print("=== 1. candle cache ===")
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            cache = json.load(f)
    usable = {p: v.get("closes", []) for p, v in cache.items()
              if isinstance(v, dict) and len(v.get("closes", [])) >= 60}
    print(f"cache entries: {len(cache)}, usable pairs (>=60 closes): "
          f"{sorted(usable)}")
    ref = json.load(open(REF))["backtest"]
    print(f"reference: {ref['trades']} trades, {ref['win_pct']}% win, "
          f"{ref['pips_net_of_spread']} net pips, "
          f"${ref['usd_net_of_spread']} net")

    print("\n=== 2. backtester vs REAL forex evaluator ===")
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "fx_evolve", os.path.join(FOREX, "forexbot-evolve.py"))
    fx = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fx)
    closes_by_pair = {p: random_walk(400, 11 + i, s)
                      for i, (p, s) in enumerate(zip(PAIRS, STARTS))}
    ref_res = fx.evaluate(closes_by_pair, 12, 26)
    tot_trades = 0
    tot_pips = 0.0
    gw = gl = 0.0
    for pair, closes in closes_by_pair.items():
        sig = strat.make_strategy("ema_cross", fast=12, slow=26)(
            make_ohlc(closes))
        res = bt_mod.backtest(closes, sig, cost={"spread_pips": 1.5,
                                                 "pip_size": pip(pair)})
        tot_trades += res["n_trades"]
        tot_pips += res["total_pips"]
        gw += sum(t["net"] for t in res["trades"] if t["net"] > 0) \
            / pip(pair)
        gl += sum(-t["net"] for t in res["trades"] if t["net"] <= 0) \
            / pip(pair)
    my_pf = gw / gl if gl else float("inf")
    print(f"real evaluator : trades={ref_res['trades']} "
          f"pips_net={ref_res['pips_net']} pf={ref_res['profit_factor']}")
    print(f"botlib backtest: trades={tot_trades} "
          f"pips_net={round(tot_pips, 1)} pf={round(my_pf, 2)}")
    print("EXACT MATCH" if (tot_trades == ref_res["trades"]
                            and abs(tot_pips - ref_res["pips_net"]) < 0.05
                            and abs(my_pf - ref_res["profit_factor"]) < 0.01)
          else "MISMATCH — investigate")

    print("\n=== 3. overfit rejection ===")
    closes = [100.0] * 200
    for i in range(5, 11):
        closes[i] = 100.0 + (i - 4) * 2.0
    for i in range(11, 200):
        closes[i] = 112.0

    def cherry_pick(ohlc):
        sig = [0] * len(ohlc["close"])
        for i in range(5, 11):
            sig[i] = 1
        return sig
    cherry_pick.factory = "cherry_pick"
    cherry_pick.params = {}

    res = val.validate_strategy(
        {"EUR_USD": make_ohlc(closes)}, cherry_pick,
        cost={"spread_pips": 1.5, "pip_size": 0.0001})
    print(f"pass={res['pass']}")
    for r in res["reasons"]:
        print(f"  - {r}")

    print("\n=== 4. H4 EMA validation verdict ===")
    if usable:
        print("REAL CANDLES available — running genuine validation")
        data = {p: make_ohlc(c) for p, c in usable.items()}
        label = "REAL"
    else:
        print("NO real candles (cache empty, OANDA in maintenance) — "
              "synthetic-data smoke test ONLY, not a genuine verdict")
        data = {p: make_ohlc(random_walk(400, 21 + i, s))
                for i, (p, s) in enumerate(zip(PAIRS, STARTS))}
        label = "SYNTHETIC"
    fn = strat.make_strategy("ema_cross", fast=12, slow=26)
    res = val.validate_strategy(
        data, fn, cost={"spread_pips": 1.5, "pip_size": 0.0001},
        costs_by_asset={"USD_JPY": {"spread_pips": 1.5,
                                    "pip_size": 0.01}})
    print(f"[{label}] pass={res['pass']}")
    print(f"  full: {res['details']['full']}")
    print(f"  OOS: {res['details']['out_of_sample']}")
    print(f"  walk-forward: {res['details']['walk_forward']}")
    for r in res["reasons"]:
        print(f"  - {r}")
    if label == "SYNTHETIC":
        print("  NOTE: re-run verify.py once OANDA recovers and the "
              "cache is repopulated for the genuine verdict.")


if __name__ == "__main__":
    main()
