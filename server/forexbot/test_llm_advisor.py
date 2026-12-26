"""Tests for the forex LLM advisor. Run: python3 test_llm_advisor.py

No network: the model is always stubbed via call_fn.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import importlib.util

_spec = importlib.util.spec_from_file_location(
    "forexbot_evolve",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "forexbot-evolve.py"))
fx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fx)

CFG = {"strategy_family": "ema_cross",
       "strategy_params": {"fast": 12, "slow": 26}}
DIRECTIVES = {"drop": [], "focus": ["rsi_mean_reversion"], "fix": []}
FAILS = 0


def check(label, cond):
    global FAILS
    if cond:
        print("PASS: %s" % label)
    else:
        print("FAIL: %s" % label)
        FAILS += 1


def good(_prompt):
    return json.dumps({
        "candidates": [
            {"family": "rsi_mean_reversion",
             "params": {"period": 14, "oversold": 30.0, "overbought": 70.0},
             "strategy_class": "swing"},
            {"family": "ema_cross",
             "params": {"fast": 10, "slow": 30},
             "strategy_class": "swing"}],
        "rationale": "mean reversion fits the losing regime"})


specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, ["flow_momentum"], [],
                                       log=lambda *_: None, call_fn=good)
check("good proposal accepted (2)", len(specs) == 2 and rep["accepted"] == 2)
check("good proposal families", [s["family"] for s in specs] ==
      ["rsi_mean_reversion", "ema_cross"])
check("good proposal params in range",
      specs[0]["params"] == {"period": 14, "oversold": 30.0, "overbought": 70.0})


def bad_families(_prompt):
    return json.dumps({"candidates": [
        {"family": "nope", "params": {}},
        {"family": "pairs_zscore", "params": {"lookback": 20, "entry_z": 2.0, "exit_z": 0.5}},
        {"family": "news_sentiment", "params": {"threshold": 0.2}},
        {"family": "flow_momentum", "params": {}}],
        "rationale": "all bad"})


specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, ["flow_momentum"], [],
                                       log=lambda *_: None, call_fn=bad_families)
check("bad families all rejected", specs == [] and rep["accepted"] == 0)


def clipped(_prompt):
    return json.dumps({"candidates": [
        {"family": "ema_cross", "params": {"fast": 100, "slow": 1},
         "strategy_class": "swing"}],
        "rationale": "out of range"})


specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, [], [],
                                       log=lambda *_: None, call_fn=clipped)
check("out-of-range params clipped",
      specs and specs[0]["params"] == {"fast": 20, "slow": 21})


tried = [{"family": "ema_cross", "params": {"fast": 10, "slow": 30},
          "components": None, "strategy_class": "swing"}]
specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, [], tried,
                                       log=lambda *_: None, call_fn=good)
check("already-tried spec rejected",
      len(specs) == 1 and specs[0]["family"] == "rsi_mean_reversion")


def composite(_prompt):
    return json.dumps({"candidates": [
        {"family": "composite",
         "components": [
             {"family": "ema_cross", "params": {"fast": 10, "slow": 30}, "weight": 1.0},
             {"family": "rsi_mean_reversion",
              "params": {"period": 14, "oversold": 30.0, "overbought": 70.0}, "weight": 0.5}],
         "strategy_class": "swing"}],
        "rationale": "blend"})


specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, [], [],
                                       log=lambda *_: None, call_fn=composite)
check("composite accepted",
      len(specs) == 1 and specs[0]["family"] == "composite"
      and len(specs[0]["components"]) == 2)


def many(_prompt):
    return json.dumps({"candidates": [
        {"family": f, "params": {}} for f in
        ["ema_cross", "macd_trend", "adx_trend", "momentum", "donchian_breakout"]],
        "rationale": "five"})


specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, [], [],
                                       log=lambda *_: None, call_fn=many)
check("candidates capped at 3", len(specs) == 3 and rep["proposed"] == 5)


specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, [], [],
                                       log=lambda *_: None,
                                       call_fn=lambda _p: None)
check("model silence returns []", specs == [] and rep["error"] != "")

specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, [], [],
                                       log=lambda *_: None,
                                       call_fn=lambda _p: "not json")
check("bad JSON returns []", specs == [])

specs, rep = fx.llm_propose_candidates(CFG, DIRECTIVES, [], [],
                                       log=lambda *_: None,
                                       call_fn=lambda _p: (_ for _ in ()).throw(
                                           RuntimeError("down")))
check("model exception returns []", specs == [])

print("FAILURES: %d" % FAILS)
sys.exit(1 if FAILS else 0)
