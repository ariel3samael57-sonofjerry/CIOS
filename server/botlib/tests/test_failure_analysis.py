"""Unit tests for botlib.failure_analysis — stdlib unittest only.

Run:  python3 tests/test_failure_analysis.py   (from the botlib directory)
  or:  python3 -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from botlib import failure_analysis as fa


def _fail(strategy="ema_cross", regime="ranging", signal="ema_cross",
          kind="losing_trade", loss=1.0, **kw):
    rec = {"kind": kind, "strategy": strategy, "regime": regime,
           "signal": signal, "loss": loss,
           "what_happened": "trend signal fired in a range and reversed",
           "assumed": "market was trending",
           "actual": "market was ranging; ADX below 25"}
    rec.update(kw)
    return rec


class TestLedger(unittest.TestCase):
    def test_record_load_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sub", "failures.jsonl")
            rec = fa.record_failure(path, _fail(loss=2.5))
            self.assertEqual(rec["kind"], "losing_trade")
            self.assertEqual(rec["loss"], 2.5)
            self.assertTrue(rec["at"])  # timestamp filled in
            loaded = fa.load_failures(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["strategy"], "ema_cross")
            self.assertEqual(loaded[0]["loss"], 2.5)
            # Append a second record: ledger accumulates.
            fa.record_failure(path, _fail(strategy="momentum", loss=1.0))
            self.assertEqual(len(fa.load_failures(path)), 2)

    def test_load_missing_file_is_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                fa.load_failures(os.path.join(d, "nope.jsonl")), [])

    def test_load_skips_malformed_lines(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "f.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"kind": "losing_trade", "strategy": "x", "loss": 1}\n')
                f.write('this is not json\n')
                f.write('{"kind": "not_a_kind"}\n')
            self.assertEqual(len(fa.load_failures(path)), 1)

    def test_unknown_kind_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                fa.record_failure(os.path.join(d, "f.jsonl"),
                                  {"kind": "mystery"})

    def test_all_kinds_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "f.jsonl")
            for kind in fa.KINDS:
                fa.record_failure(path, {"kind": kind})
            self.assertEqual(len(fa.load_failures(path)), len(fa.KINDS))


class TestAnalyze(unittest.TestCase):
    def _ledger(self):
        # Strategy X (ema_cross) loses 5 times in ranging markets on
        # the EMA signal; twice elsewhere (below threshold on its own).
        fails = [_fail(loss=1.0) for _ in range(5)]
        fails += [_fail(regime="trending", signal="rsi", loss=0.5,
                       what_happened="other", assumed="a", actual="b")
                  for _ in range(2)]
        fails += [_fail(strategy="momentum", regime="volatile",
                       signal="momentum", loss=3.0) for _ in range(4)]
        return fails

    def test_recurring_pattern_detected_with_counts(self):
        lessons = fa.analyze_failures(self._ledger())
        self.assertEqual(lessons["total_failures"], 11)
        pats = [p for p in lessons["patterns"]
                if p.get("strategy") == "ema_cross"
                and p.get("regime") == "ranging"]
        self.assertTrue(pats, "ema_cross/ranging pattern missing")
        pat = pats[0]
        self.assertEqual(pat["count"], 5)
        self.assertAlmostEqual(pat["total_loss"], 5.0)
        self.assertAlmostEqual(pat["avg_loss"], 1.0)
        self.assertIn("trending", pat["why"])  # assumed trending...
        self.assertIn("ranging", pat["why"])   # ...but actually ranging

    def test_pattern_below_threshold_not_reported(self):
        fails = [_fail(regime="trending", signal="rsi", loss=0.5)
                 for _ in range(2)]
        lessons = fa.analyze_failures(fails)
        self.assertEqual(lessons["patterns"], [])
        self.assertTrue(lessons["notes"])

    def test_accumulates_over_whole_history(self):
        # 2 failures: no pattern.  Append a 3rd: the pattern appears
        # without the caller recomputing anything from scratch.
        fails = [_fail(loss=1.0) for _ in range(2)]
        self.assertEqual(fa.analyze_failures(fails)["patterns"], [])
        fails.append(_fail(loss=1.0))
        pats = fa.analyze_failures(fails)["patterns"]
        self.assertTrue(any(p["count"] == 3 for p in pats))

    def test_per_dimension_totals(self):
        lessons = fa.analyze_failures(self._ledger())
        self.assertEqual(lessons["by_strategy"]["ema_cross"]["count"], 7)
        self.assertAlmostEqual(
            lessons["by_strategy"]["momentum"]["total_loss"], 12.0)
        self.assertEqual(lessons["by_kind"]["losing_trade"], 11)


class TestRuleChanges(unittest.TestCase):
    def test_proposes_disabling_in_ranging_markets(self):
        fails = [_fail(loss=1.0) for _ in range(5)]
        lessons = fa.analyze_failures(fails)
        rules = fa.decision_rule_changes(lessons)
        texts = [r["rule"] for r in rules]
        self.assertTrue(
            any("disable strategy ema_cross in ranging markets" in t
                for t in texts),
            f"no disable rule in {texts}")
        disable = [r for r in rules
                   if r["rule"].startswith("disable strategy ema_cross")][0]
        self.assertEqual(disable["action"], "disable")
        self.assertEqual(disable["target"]["strategy"], "ema_cross")
        self.assertEqual(disable["target"]["regime"], "ranging")
        self.assertIn("5 occurrences", disable["evidence"])
        self.assertEqual(disable["confidence"], "medium")

    def test_rules_are_concrete_never_vague(self):
        fails = [_fail(loss=1.0) for _ in range(5)]
        fails += [_fail(strategy="momentum", regime="volatile",
                       signal="momentum", loss=3.0) for _ in range(4)]
        rules = fa.decision_rule_changes(fa.analyze_failures(fails))
        self.assertTrue(rules)
        for r in rules:
            self.assertIn(r["action"],
                          ("disable", "avoid", "tighten", "retest"))
            self.assertTrue(r["rule"])
            self.assertTrue(r["evidence"])
            self.assertIn(r["confidence"], ("high", "medium", "low"))

    def test_asset_pattern_detected(self):
        fails = [_fail(asset="XXMRZUSD", loss=4.0) for _ in range(4)]
        fails += [_fail(asset="XETHZUSD", loss=1.0)]
        lessons = fa.analyze_failures(fails)
        pats = [p for p in lessons["patterns"]
                if p.get("asset") == "XXMRZUSD"]
        self.assertTrue(pats)
        self.assertEqual(pats[0]["count"], 4)
        self.assertAlmostEqual(pats[0]["total_loss"], 16.0)
        self.assertAlmostEqual(
            lessons["by_asset"]["XXMRZUSD"]["total_loss"], 16.0)
        rules = fa.decision_rule_changes(lessons)
        self.assertTrue(any(
            "avoid asset XXMRZUSD for strategy ema_cross" in r["rule"]
            for r in rules))

    def test_no_rules_without_patterns(self):
        lessons = fa.analyze_failures([_fail(loss=1.0)])
        self.assertEqual(fa.decision_rule_changes(lessons), [])

    def test_high_confidence_at_ten_occurrences(self):
        fails = [_fail(loss=1.0) for _ in range(10)]
        rules = fa.decision_rule_changes(fa.analyze_failures(fails))
        disable = [r for r in rules
                   if r["action"] == "disable"][0]
        self.assertEqual(disable["confidence"], "high")


class TestWiringHelpers(unittest.TestCase):
    def test_trade_to_failure(self):
        rec = fa.trade_to_failure(
            {"strategy": "kraken_paper", "pair": "XXMRZUSD",
             "pnl": -115.7, "regime": "volatile"},
            what_happened="catastrophic stop hit",
            assumed="position sized safely",
            actual="tail move exceeded the stop distance")
        self.assertEqual(rec["kind"], "losing_trade")
        self.assertEqual(rec["asset"], "XXMRZUSD")
        self.assertAlmostEqual(rec["loss"], 115.7)
        with self.assertRaises(ValueError):
            fa.trade_to_failure({"strategy": "x", "pnl": 5.0})

    def test_gate_rejection_to_failure(self):
        rec = fa.gate_rejection_to_failure(
            {"family": "ema_cross", "params": {"fast": 3, "slow": 9}},
            "out_of_sample_net <= 0")
        self.assertEqual(rec["kind"], "gate_rejection")
        self.assertEqual(rec["loss"], 0.0)
        self.assertIn("out_of_sample_net", rec["what_happened"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
