"""Tests for botlib sentiment / event-study / news-strategy modules.

Stdlib unittest only. Run from /root/cios/botlib as:
    python3 tests/test_sentiment.py
"""

"""Package-import mirror of test_sentiment.py: same scenarios, but importing the
modules as botlib.* so coverage.py attributes the executed lines
to the botlib package the gate measures. The original file is
untouched; this file only changes the imports."""


import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from botlib.sentiment import (aggregate_events, aggregate_sentiment, load_intel_items,
                            score_text)
from botlib.event_study import event_study
from botlib.news_strategy import (expected_move, generate_signals, news_signals,
                                register_news_strategies)


class TestScoreText(unittest.TestCase):
    def test_clearly_bullish(self):
        r = score_text("Bitcoin surges to record high as ETF inflows accelerate")
        self.assertGreater(r["score"], 0.2)
        self.assertEqual(r["label"], "positive")
        self.assertGreater(r["magnitude"], 0)

    def test_clearly_bearish(self):
        r = score_text("Exchange hacked, millions stolen as bitcoin crashes")
        self.assertLess(r["score"], -0.2)
        self.assertEqual(r["label"], "negative")

    def test_neutral(self):
        r = score_text("Bitcoin trades near $59,000 as traders await the weekend")
        self.assertAlmostEqual(r["score"], 0.0, places=2)
        self.assertEqual(r["label"], "neutral")
        self.assertEqual(r["magnitude"], 0.0)

    def test_negation_flips(self):
        # "crash" alone is strongly negative; negated it must not stay negative.
        neg = score_text("Bitcoin does not crash as fears ease")
        pos = score_text("Bitcoin crashes as fears grow")
        self.assertGreater(neg["score"], pos["score"])
        self.assertNotEqual(neg["label"], "negative")
        hike = score_text("Fed signals no rate hike this year")
        self.assertGreater(hike["score"], 0.0)

    def test_kinds_detected(self):
        r = score_text("SEC sues exchange over alleged fraud")
        self.assertIn("regulatory_neg", r["kinds"])
        r2 = score_text("Ethereum upgrade launches on mainnet")
        self.assertIn("upgrade", r2["kinds"])

    def test_score_bounds(self):
        r = score_text("crash crash crash hack hacked recession bankrupt crash")
        self.assertGreaterEqual(r["score"], -1.0)
        self.assertLessEqual(r["score"], 1.0)


class TestAggregate(unittest.TestCase):
    def test_aggregation_and_empty_bars(self):
        # Three items in bar 0, one in bar 2 (bar 1 empty -> 0.0).
        items = [
            {"ts": 100, "source": "t", "title": "", "text": "Bitcoin surges to record high",
             "assets": ["XXBTZUSD"]},
            {"ts": 200, "source": "t", "title": "", "text": "Bitcoin rallies hard",
             "assets": ["XXBTZUSD"]},
            {"ts": 300, "source": "t", "title": "", "text": "Bitcoin trades near $59,000",
             "assets": ["XXBTZUSD"]},
            {"ts": 7200 + 100, "source": "t", "title": "", "text": "Exchange hacked, bitcoin crashes",
             "assets": ["XXBTZUSD"]},
        ]
        series = aggregate_sentiment(items, "XXBTZUSD", window=3600)
        self.assertEqual(sorted(series), [0, 3600, 7200])
        self.assertGreater(series[0], 0.1)   # two bullish + one neutral
        self.assertEqual(series[3600], 0.0)  # empty bar
        self.assertLess(series[7200], -0.2)  # bearish bar

    def test_aggregate_events(self):
        items = [{"ts": 100, "source": "t", "title": "", "text": "Exchange hacked",
                  "assets": ["XXBTZUSD"]}]
        evs = aggregate_events(items, "XXBTZUSD")
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0][2], "hack")
        self.assertLess(evs[0][1], 0)

    def test_load_webintel_history(self):
        rows = [
            {"ts": 1000, "coins": {"XXBTZUSD": {"score": -0.5, "events": ["hack"], "n": 2}},
             "fear_greed": 11},
            {"ts": 2000, "coins": {"XETHZUSD": {"score": 0.3, "events": ["upgrade"], "n": 1}},
             "fear_greed": 12},
        ]
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "webintel-history.jsonl")
            with open(p, "w") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
            items = load_intel_items(p)
        btc = [i for i in items if "XXBTZUSD" in i["assets"]]
        self.assertEqual(len(btc), 1)
        self.assertEqual(btc[0]["score"], -0.5)
        self.assertEqual(btc[0]["kinds"], ["hack"])
        fg = [i for i in items if "fear_greed" in i["kinds"]]
        self.assertEqual(len(fg), 2)
        self.assertAlmostEqual(fg[0]["score"], (11 - 50) / 50.0)


class TestEventStudy(unittest.TestCase):
    def test_known_shock_measured(self):
        # Flat at 100, then a +5% step exactly at the event bar, flat after.
        prices = [(t * 3600, 100.0) for t in range(10)]
        prices += [(t * 3600, 105.0) for t in range(10, 30)]
        # Positive event at t=10h (price already stepped at that bar's close).
        res = event_study(prices, [(10 * 3600, 0.8, "bullish")],
                          windows=(3600, 86400))
        self.assertEqual(res["n_usable"], 1)
        self.assertAlmostEqual(res["overall"][3600]["mean"], 0.0, places=6)
        # +24h window: price at t=34h is 105 vs base 105 -> 0; use a cleaner
        # second case below for the forward move; here check the step itself.
        self.assertEqual(res["overall"][3600]["n"], 1)

    def test_forward_move_matches(self):
        # Price steps +5% one hour AFTER the event bar.
        prices = [(t * 3600, 100.0) for t in range(10)]
        prices += [(t * 3600, 105.0) for t in range(10, 40)]
        res = event_study(prices, [(9 * 3600, 0.8, "bullish")],
                          windows=(3600, 14400))
        # base = close at t=9h (100); +1h -> close at t=10h (105) => +5%
        self.assertAlmostEqual(res["overall"][3600]["mean"], 0.05, places=6)
        self.assertAlmostEqual(res["overall"][14400]["mean"], 0.05, places=6)
        self.assertEqual(res["overall"][3600]["hit_rate"], 1.0)
        # Pre-trend control: flat before the event.
        self.assertAlmostEqual(res["overall"][3600]["pre_mean"], 0.0, places=6)

    def test_negative_event_hit_rate(self):
        prices = [(t * 3600, 100.0) for t in range(10)]
        prices += [(t * 3600, 95.0) for t in range(10, 40)]
        res = event_study(prices, [(9 * 3600, -0.9, "hack")], windows=(3600,))
        self.assertAlmostEqual(res["overall"][3600]["mean"], -0.05, places=6)
        self.assertEqual(res["overall"][3600]["hit_rate"], 1.0)
        self.assertEqual(res["by_kind"]["hack"][3600]["n"], 1)

    def test_window_past_end_skipped(self):
        prices = [(t * 3600, 100.0) for t in range(10)]
        res = event_study(prices, [(9 * 3600, 0.8, "bullish")], windows=(86400,))
        self.assertEqual(res["overall"][86400]["n"], 0)
        self.assertEqual(res["overall"][86400]["skipped"], 1)


class TestNewsStrategy(unittest.TestCase):
    def test_signals_from_series(self):
        series = {0: 0.8, 3600: -0.7, 7200: 0.05, 10800: 0.0}
        bars, pos = news_signals(series, threshold=0.2)
        self.assertEqual(bars, [0, 3600, 7200, 10800])
        self.assertEqual(pos, [1, -1, 0, 0])

    def test_event_study_gate_blocks_contradicted_kind(self):
        # History says "hack" news is followed by +1% on average (mean reversion
        # / buy-the-dip): a negative hack reading must NOT go short.
        results = {"by_kind": {"hack": {86400: {"n": 10, "mean": 0.01,
                                                "median": 0.01, "hit_rate": 0.4,
                                                "t_stat": 1.0, "significant": False}}},
                   "overall": {86400: {"n": 10, "mean": 0.0, "median": 0.0,
                                       "hit_rate": 0.5, "t_stat": 0.0,
                                       "significant": False}}}
        series = {0: (-0.8, "hack")}
        _, pos = news_signals(series, event_study_results=results, threshold=0.2)
        self.assertEqual(pos, [0])

    def test_event_study_gate_allows_validated_kind(self):
        results = {"by_kind": {"upgrade": {86400: {"n": 12, "mean": 0.02,
                                                   "median": 0.015, "hit_rate": 0.75,
                                                   "t_stat": 2.5, "significant": True}}},
                   "overall": {86400: {"n": 12, "mean": 0.0, "median": 0.0,
                                       "hit_rate": 0.5, "t_stat": 0.0,
                                       "significant": False}}}
        series = {0: (0.6, "upgrade")}
        _, pos = news_signals(series, event_study_results=results, threshold=0.2)
        self.assertEqual(pos, [1])
        self.assertAlmostEqual(expected_move(0.6, "upgrade", results), 0.012, places=6)

    def test_generate_signals_interface(self):
        ohlc = {"ts": [0, 3600, 7200, 10800, 14400],
                "close": [100, 101, 102, 103, 104]}
        # No sentiment at all -> flat everywhere, same length as bars.
        self.assertEqual(generate_signals(ohlc), [0, 0, 0, 0, 0])
        # Sentiment arrives at t=7200; bars before it stay flat, later bars long.
        sig = generate_signals(ohlc, sentiment_series={7200: 0.8})
        self.assertEqual(sig, [0, 0, 1, 1, 1])
        # Row-form ohlc also accepted.
        rows = [(t, c, c, c, c) for t, c in zip(ohlc["ts"], ohlc["close"])]
        self.assertEqual(generate_signals(rows, sentiment_series={7200: 0.8}),
                         [0, 0, 1, 1, 1])

    def test_register(self):
        registry = {}
        names = register_news_strategies(registry)
        self.assertIn("news_sentiment", names)
        self.assertIn("news_sentiment", registry)
        ohlc = {"ts": [0, 3600], "close": [100, 101]}
        self.assertEqual(registry["news_sentiment"](ohlc), [0, 0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
