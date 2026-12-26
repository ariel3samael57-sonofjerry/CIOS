"""Unit tests for botlib strategy classes — stdlib unittest only.

Run:  python3 tests/test_strategy_classes.py   (from the botlib directory)
  or:  python3 -m unittest discover -s tests -v
"""

import math
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from botlib import strategies as strat
bt = __import__("importlib").import_module("botlib.backtest")

# Snapshot of REGISTRY at import time.  test_flows.py deliberately
# registers flow_momentum/flow_leader into the REAL REGISTRY when the
# full suite runs (its test_register_flow_strategies_real_registry),
# and those flow strategies live in flows.py, not strategies.py, so
# they are not class-tagged here.  Snapshotting keeps this test about
# the strategies this module owns.
_REGISTRY_AT_IMPORT = sorted(strat.REGISTRY)


def make_ohlc(closes, spread=0.02):
    closes = [float(c) for c in closes]
    n = len(closes)
    return {"open": closes, "high": [c + spread for c in closes],
            "low": [c - spread for c in closes], "close": closes,
            "volume": [100.0] * n}


def random_walk(n, seed=1, start=100.0, drift=0.0005, vol=0.01):
    rng = random.Random(seed)
    out = [start]
    for _ in range(n - 1):
        out.append(out[-1] * math.exp(drift + rng.gauss(0, vol)))
    return out


class TestClassRegistry(unittest.TestCase):
    def test_every_registry_strategy_has_a_class_tag(self):
        for name in _REGISTRY_AT_IMPORT:
            tags = strat.STRATEGY_CLASS_TAGS.get(name)
            self.assertTrue(tags, f"{name} has no class tag")
            for tag in tags:
                self.assertIn(tag, strat.STRATEGY_CLASSES)
        # And the tag table covers exactly the strategies owned here
        # (no stale tags for removed strategies).
        self.assertEqual(sorted(strat.STRATEGY_CLASS_TAGS),
                         _REGISTRY_AT_IMPORT)

    def test_every_class_has_a_native_strategy(self):
        natives = {"scalping": "rsi_ema_scalp",
                   "swing": "swing_breakout",
                   "position": "position_trend",
                   "aggressive_growth": "aggressive_momentum_breakout"}
        for cls, native in natives.items():
            self.assertIn(native, strat.REGISTRY)
            self.assertIn(native, strat.strategies_by_class(cls))
            self.assertEqual(strat.classes_of_strategy(native), [cls])

    def test_classes_have_required_fields(self):
        for name, cls in strat.STRATEGY_CLASSES.items():
            for field in ("name", "horizon", "description",
                          "risk_profile", "typical_holding", "turnover",
                          "parameter_ranges"):
                self.assertIn(field, cls, f"{name} missing {field}")
            self.assertEqual(cls["name"], name)
            self.assertTrue(cls["parameter_ranges"])

    def test_strategies_by_class_sets(self):
        self.assertIn("rsi_ema_scalp", strat.strategies_by_class("scalping"))
        self.assertIn("ema_cross", strat.strategies_by_class("scalping"))
        self.assertIn("ema_cross", strat.strategies_by_class("swing"))
        self.assertIn("ema_cross", strat.strategies_by_class("position"))
        self.assertIn("position_trend",
                      strat.strategies_by_class("position"))
        self.assertNotIn("position_trend",
                         strat.strategies_by_class("scalping"))
        self.assertIn("aggressive_momentum_breakout",
                      strat.strategies_by_class("aggressive_growth"))
        self.assertNotIn("position_trend",
                         strat.strategies_by_class("aggressive_growth"))
        with self.assertRaises(ValueError):
            strat.strategies_by_class("nope")

    def test_multi_class_membership(self):
        # ema_cross is scalping with fast params, swing/position slow.
        self.assertEqual(
            sorted(strat.classes_of_strategy("ema_cross")),
            ["position", "scalping", "swing"])
        with self.assertRaises(KeyError):
            strat.classes_of_strategy("nope")


class TestClassNativeStrategies(unittest.TestCase):
    def test_natives_produce_valid_signals(self):
        ohlc = make_ohlc(random_walk(300, seed=7))
        for name in ("rsi_ema_scalp", "swing_breakout", "position_trend",
                     "aggressive_momentum_breakout"):
            fn = strat.make_strategy(name)
            sigs = fn(ohlc)
            self.assertEqual(len(sigs), 300, name)
            self.assertTrue(all(s in (-1, 0, 1) for s in sigs), name)
            self.assertTrue(any(s != 0 for s in sigs),
                            f"{name} never signals")

    def test_position_trend_never_shorts(self):
        ohlc = make_ohlc(random_walk(400, seed=3, drift=-0.001))
        sigs = strat.make_strategy("position_trend")(ohlc)
        self.assertTrue(all(s in (0, 1) for s in sigs))

    def test_kelly_size_is_quantified(self):
        fn = strat.make_strategy("aggressive_momentum_breakout")
        size = strat.kelly_size_for(fn, 0.4, 2.0, -1.0)
        # p=0.4, b=2: full Kelly 0.4-0.6/2=0.1; half-Kelly 0.05.
        self.assertAlmostEqual(size, 0.05)
        self.assertEqual(
            strat.kelly_size_for(fn, 0.3, 1.0, -2.0), 0.0)  # no edge
        self.assertLessEqual(
            strat.kelly_size_for(fn, 0.9, 5.0, -1.0), 0.25)  # capped


class TestClassSampling(unittest.TestCase):
    def test_sample_with_class_returns_only_that_class(self):
        for cls in strat.STRATEGY_CLASSES:
            specs = strat.sample_candidates(rng=42, n=20,
                                            strategy_class=cls)
            allowed = set(strat.strategies_by_class(cls))
            for spec in specs:
                self.assertEqual(spec.get("strategy_class"), cls)
                fams = ([c["family"] for c in spec["components"]]
                        if spec["family"] == "composite"
                        else [spec["family"]])
                for fam in fams:
                    self.assertIn(fam, allowed,
                                  f"{fam} not in class {cls}")

    def test_sample_with_class_uses_class_param_ranges(self):
        specs = strat.sample_candidates(rng=1, n=30,
                                        strategy_class="scalping")
        for spec in specs:
            if spec["family"] == "composite":
                continue
            if spec["family"] == "ema_cross":
                self.assertLessEqual(spec["params"]["fast"], 8)
                self.assertLessEqual(spec["params"]["slow"], 20)
        specs = strat.sample_candidates(rng=1, n=30,
                                        strategy_class="position")
        for spec in specs:
            if spec["family"] == "composite":
                continue
            if spec["family"] == "ema_cross":
                self.assertGreaterEqual(spec["params"]["slow"], 50)

    def test_sample_unknown_class_rejected(self):
        with self.assertRaises(ValueError):
            strat.sample_candidates(rng=1, strategy_class="nope")

    def test_sample_without_class_unchanged(self):
        specs = strat.sample_candidates(rng=5, n=6)
        self.assertEqual(len(specs), 6)
        self.assertTrue(all("strategy_class" not in s for s in specs))


class TestClassBacktest(unittest.TestCase):
    def test_backtest_result_carries_class_label(self):
        ohlc = make_ohlc(random_walk(300, seed=11))
        res = strat.backtest_strategy("rsi_ema_scalp", ohlc)
        self.assertEqual(res["strategy"], "rsi_ema_scalp")
        self.assertEqual(res["strategy_class"], "scalping")
        self.assertEqual(res["classes"], ["scalping"])
        self.assertIn("turnover", res)
        self.assertIn("signal_changes", res)
        self.assertGreaterEqual(res["turnover"], 0.0)

    def test_backtest_direct_class_param(self):
        ohlc = make_ohlc(random_walk(200, seed=2))
        fn = strat.make_strategy("ema_cross", fast=5, slow=10)
        res = bt.backtest(ohlc, fn(ohlc), strategy_class="scalping")
        self.assertEqual(res["strategy_class"], "scalping")
        res2 = bt.backtest(ohlc, fn(ohlc))
        self.assertIsNone(res2["strategy_class"])

    def test_class_metrics(self):
        ohlc = make_ohlc(random_walk(300, seed=11))
        res = strat.backtest_strategy("swing_breakout", ohlc)
        m = strat.class_metrics(res)
        self.assertEqual(set(m), {"win_rate", "profit_factor",
                                  "max_drawdown", "turnover", "n_trades",
                                  "total_pnl", "expectancy"})
        self.assertEqual(m["n_trades"], res["n_trades"])
        self.assertEqual(strat.class_metrics({"n_trades": 0}), {})

    def test_turnover_differs_by_class(self):
        # On the same data, the scalping native should turn over more
        # than the position native.
        ohlc = make_ohlc(random_walk(400, seed=4))
        scalp = strat.backtest_strategy("rsi_ema_scalp", ohlc)
        pos = strat.backtest_strategy("position_trend", ohlc)
        self.assertGreaterEqual(scalp["signal_changes"],
                                pos["signal_changes"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
