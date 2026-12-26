"""Tests for botlib/relationships.py -- stdlib unittest only.

Run from /root/cios/botlib as:  python3 tests/test_relationships.py
"""
import json
import math
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from botlib import relationships as rel

try:
    sys.path.insert(0, os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from botlib.strategies import REGISTRY as _REAL_REGISTRY
    _HAS_REAL_REGISTRY = True
except ImportError:
    _REAL_REGISTRY = None
    _HAS_REAL_REGISTRY = False


def _rand_walk(rng, n, start=100.0, vol=0.01):
    out = [start]
    for _ in range(n - 1):
        out.append(out[-1] * math.exp(rng.gauss(0, vol)))
    return out


class TestPersistence(unittest.TestCase):
    def test_append_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "hist.jsonl")
            rel.append_snapshot(path, {"ts": 1000,
                                       "prices": {"BTC": 90000.0,
                                                  "ETH": 3000.0}})
            rel.append_snapshot(path, {"ts": 2000,
                                       "prices": {"BTC": 91000.0}})
            hist = rel.load_history(path)
            self.assertEqual(hist["ts"], [1000, 2000])
            self.assertEqual(hist["prices"]["BTC"], [90000.0, 91000.0])
            self.assertEqual(hist["prices"]["ETH"], [3000.0, None])

    def test_load_missing_file_is_empty_not_error(self):
        hist = rel.load_history("/nonexistent-dir-xyz/hist.jsonl")
        self.assertEqual(hist["ts"], [])
        self.assertEqual(hist["prices"], {})

    def test_align_series_drops_stale_asset(self):
        # STALE covers only old bars; A/B cover recent bars.  The
        # shared grid must be the recent bars with STALE dropped,
        # not an empty study.
        series = {"A": [100.0, 101.0, 102.0, 103.0],
                  "B": [50.0, 51.0, 52.0, 53.0],
                  "STALE": [10.0, 11.0, 12.0]}
        ts = {"A": [300, 600, 900, 1200],
              "B": [300, 600, 900, 1200],
              "STALE": [100, 200, 300]}
        out = rel.align_series(series, ts, min_grid=2)
        self.assertEqual(sorted(out), ["A", "B"])
        self.assertEqual(out["A"], [100.0, 101.0, 102.0, 103.0])

    def test_snapshot_prices_from_datasources_shape(self):
        snap = {"generated_at": "2026-11-28T00:00:00+00:00", "sources": {
            "coingecko": {"ok": True, "data": {
                "bitcoin": {"usd": 90000.0}, "ethereum": {"usd": 3000.0}}},
            "kraken-btc": {"last": 90100.0},
            "yahoo-sp500": {"ok": True, "data": {"last_price": 6800.0}},
            "yahoo-gold": {"ok": False},
        }}
        prices = rel.snapshot_prices(snap)
        self.assertAlmostEqual(prices["BITCOIN"], 90000.0)
        self.assertAlmostEqual(prices["BTC"], 90100.0)
        self.assertAlmostEqual(prices["SP500"], 6800.0)
        self.assertNotIn("GOLD", prices)


class TestCorrelations(unittest.TestCase):
    def test_rolling_correlation_known_value(self):
        rng = random.Random(7)
        # Two return series with known ~0.8 correlation.
        x = [rng.gauss(0, 1) for _ in range(300)]
        y = [0.8 * xi + 0.6 * rng.gauss(0, 1) for xi in x]
        roll = rel.rolling_correlation(x, y, window=50)
        tail = [v for v in roll[-50:] if v is not None]
        self.assertTrue(tail)
        self.assertAlmostEqual(sum(tail) / len(tail), 0.8, delta=0.12)

    def test_full_correlation_insufficient_data(self):
        rec = rel.full_correlation([0.01] * 5, [0.02] * 5)
        self.assertEqual(rec["status"], "insufficient data")
        self.assertEqual(rec["n"], 5)

    def test_correlation_by_regime_flags_flip(self):
        rng = random.Random(3)
        # Regime A: positively correlated; regime B: negatively.
        a, b, reg = [], [], []
        for _ in range(100):
            x = rng.gauss(0, 1)
            a.append(x)
            b.append(x + rng.gauss(0, 0.1))
            reg.append("A")
        for _ in range(100):
            x = rng.gauss(0, 1)
            a.append(x)
            b.append(-x + rng.gauss(0, 0.1))
            reg.append("B")
        out = rel.correlation_by_regime(a, b, reg, min_obs=30)
        self.assertGreater(out["by_regime"]["A"]["correlation"], 0.8)
        self.assertLess(out["by_regime"]["B"]["correlation"], -0.8)
        self.assertTrue(out["regime_dependent"])


class TestLeadLag(unittest.TestCase):
    def test_lead_lag_exact_two_bar_lag(self):
        rng = random.Random(11)
        a = [rng.gauss(0, 1) for _ in range(300)]
        # b follows a with exactly a 2-bar lag (+ small noise).
        b = [0.0, 0.0] + [a[i - 2] + rng.gauss(0, 0.1)
                          for i in range(2, 300)]
        out = rel.lead_lag(a, b, max_lag=5)
        self.assertEqual(out["best_lag"], 2)
        self.assertEqual(out["leader"], "a")
        self.assertGreater(out["best_corr"], 0.8)

    def test_lead_lag_insufficient_data(self):
        out = rel.lead_lag([0.1] * 10, [0.1] * 10, max_lag=5)
        self.assertEqual(out["status"], "insufficient data")


class TestCointegrationBeta(unittest.TestCase):
    def test_cointegration_detects_pair_rejects_random_walks(self):
        rng = random.Random(5)
        x = _rand_walk(rng, 300)
        # y cointegrated with x: y = 2x + stationary noise.
        y = [2.0 * xi + rng.gauss(0, 5.0) for xi in x]
        z = _rand_walk(rng, 300, start=50.0)
        res = rel.cointegrated_pairs({"X": x, "Y": y, "Z": z})
        by_pair = {(p["a"], p["b"]): p for p in res["pairs"]}
        self.assertTrue(by_pair[("X", "Y")]["cointegrated"])
        self.assertAlmostEqual(by_pair[("X", "Y")]["hedge_ratio"], 2.0,
                               delta=0.15)
        self.assertIsNotNone(by_pair[("X", "Y")]["half_life_bars"])
        self.assertFalse(by_pair[("X", "Z")]["cointegrated"])
        self.assertFalse(by_pair[("Y", "Z")]["cointegrated"])

    def test_beta_known_slope_two(self):
        rng = random.Random(9)
        market = [rng.gauss(0, 0.01) for _ in range(300)]
        asset = [2.0 * m + rng.gauss(0, 0.002) for m in market]
        out = rel.beta(asset, market)
        self.assertAlmostEqual(out["beta"], 2.0, delta=0.15)
        self.assertGreater(out["r_squared"], 0.9)


class TestShockPropagation(unittest.TestCase):
    def test_shock_propagates_and_speed_measured(self):
        rng = random.Random(13)
        n = 400
        shock = [rng.gauss(0, 0.005) for _ in range(n)]
        follower = [rng.gauss(0, 0.005) for _ in range(n)]
        # Inject 10 shocks of +5%; follower jumps +2% on the next bar.
        events = list(range(20, n - 15, 35))
        for i in events:
            shock[i] = 0.05
            follower[i + 1] += 0.02
        out = rel.shock_propagation({"SHOCK": shock, "FOLL": follower},
                                    "SHOCK", shock_threshold=0.03,
                                    horizon=6)
        self.assertEqual(out["n_events"], len(events))
        foll = out["assets"]["FOLL"]
        self.assertGreater(foll["mean_move_horizon"], 0.01)
        self.assertEqual(foll["speed_bars"], 1)
        self.assertFalse(foll["insulated"])

    def test_shock_insufficient_events(self):
        out = rel.shock_propagation(
            {"A": [0.001] * 100, "B": [0.001] * 100}, "A",
            shock_threshold=0.03)
        self.assertEqual(out["status"], "insufficient data")


class TestSignals(unittest.TestCase):
    def test_spread_signal_direction_on_stretched_spread(self):
        rng = random.Random(21)
        # Cointegrated pair, then force the spread far above its mean.
        a = _rand_walk(rng, 200, start=100.0, vol=0.005)
        b = [x / 2.0 + rng.gauss(0, 0.5) for x in a]
        a = a + [a[-1] + 20.0] * 30  # stretch leg A up for 30 bars
        b = b + b[-30:]
        sig = rel.spread_signal(a, b, hedge_ratio=2.0, z_threshold=2.0,
                                lookback=20)
        self.assertEqual(len(sig), len(a))
        self.assertIn(-1, sig[-10:])  # stretched rich -> short spread
        self.assertTrue(all(s in (-1, 0, 1) for s in sig))

    def test_lead_lag_signal_uses_lagged_leader_only(self):
        leader_rets = [0.0, 0.05, 0.0, 0.0, -0.05, 0.0]
        follower = [100.0] * 6
        sig = rel.lead_lag_signal(leader_rets, follower, lag=2,
                                  threshold=0.01)
        self.assertEqual(sig, [0, 0, 0, 1, 0, 0, 0][:6])
        # bar 3 fires on the +5% leader return at bar 1 (lag 2);
        # bar 5 would fire on the -5% at bar 4 -> -1 at index 6 is out
        # of range, so check the negative case with a longer series.
        leader2 = [0.0] * 8
        leader2[4] = -0.05
        sig2 = rel.lead_lag_signal(leader2, [100.0] * 8, lag=2,
                                   threshold=0.01)
        self.assertEqual(sig2[6], -1)

    def test_correlation_breakdown_signal(self):
        rng = random.Random(31)
        x = [rng.gauss(0, 1) for _ in range(200)]
        # First 120 bars tightly linked, then independent.
        y = [xi + rng.gauss(0, 0.1) for xi in x[:120]] + \
            [rng.gauss(0, 1) for _ in range(80)]
        sig = rel.correlation_breakdown_signal(x, y, window=20,
                                               threshold=0.5,
                                               baseline_window=100)
        self.assertEqual(len(sig), len(x))
        self.assertTrue(any(sig[150:]))  # breakdown flagged late
        self.assertFalse(any(sig[100:110]))  # not flagged while tight

    def test_register_strategies(self):
        reg = {} if not _HAS_REAL_REGISTRY else dict(_REAL_REGISTRY)
        rel.register_relationship_strategies(reg)
        for name in ("rel_lead_lag", "rel_spread", "rel_corr_breakdown"):
            self.assertIn(name, reg)
        fn = reg["rel_lead_lag"](lag=1, threshold=0.001)
        ohlc = {"close": [100.0, 101.0, 102.0, 103.0],
                "close_leader": [50.0, 51.0, 52.0, 53.0]}
        sig = fn(ohlc)
        self.assertEqual(len(sig), 4)
        self.assertTrue(all(s in (-1, 0, 1) for s in sig))


class TestStudyAndCompare(unittest.TestCase):
    def test_run_study_on_synthetic_series(self):
        rng = random.Random(41)
        btc_rets = [rng.gauss(0, 0.01) for _ in range(299)]
        btc = [100.0]
        for r in btc_rets:
            btc.append(btc[-1] * math.exp(r))
        # ETH tracks BTC returns tightly (0.9x + small noise).
        eth = [50.0]
        for r in btc_rets:
            eth.append(eth[-1] * math.exp(0.9 * r + rng.gauss(0, 0.002)))
        sol = _rand_walk(rng, 300, start=200.0)
        rep = rel.run_relationship_study({"BTC": btc, "ETH": eth,
                                          "SOL": sol}, market="BTC")
        self.assertEqual(rep["n_bars"], 300)
        top = rep["correlations"]["strongest"][0]
        self.assertEqual({top["a"], top["b"]}, {"BTC", "ETH"})
        self.assertGreater(top["correlation"], 0.9)
        self.assertIsInstance(rep["cointegrated"]["pairs"], list)
        self.assertIn("ETH", rep["betas"])
        self.assertAlmostEqual(rep["betas"]["ETH"]["beta"], 0.9,
                               delta=0.15)

    def test_compare_studies_detects_break_and_flip(self):
        prev = {"correlations": {"all": [
            {"a": "A", "b": "B", "correlation": 0.8},
            {"a": "A", "b": "C", "correlation": 0.6}]},
            "cointegrated": {"pairs": [
                {"a": "A", "b": "B", "cointegrated": True}]}}
        new = {"correlations": {"all": [
            {"a": "A", "b": "B", "correlation": 0.1},
            {"a": "A", "b": "C", "correlation": -0.6}]},
            "cointegrated": {"pairs": []}}
        diff = rel.compare_studies(prev, new)
        self.assertEqual(len(diff["broken"]), 1)
        self.assertEqual(diff["broken"][0]["a"], "A")
        self.assertEqual(len(diff["flipped"]), 1)
        self.assertEqual(diff["lost_cointegrated"], [("A", "B")])


if __name__ == "__main__":
    unittest.main()
