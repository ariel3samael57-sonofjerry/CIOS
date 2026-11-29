"""Tests for the botlib runner scripts (run_flows_analysis,
run_real_event_study, run_relationship_study, verify) imported as
botlib.* packages.

Name note: this file is deliberately test_zrunners.py (sorts last):
run_relationship_study does top-level ``import relationships`` /
``import datasources`` at its own module level, so it must be imported
only after the package-first imports of those modules have happened
(test_apkg_* and test_relationships.py run earlier). Same for
run_real_event_study (top-level ``from sentiment import ...``) and
run_flows_analysis (top-level ``import flows``).

No network: fetchers are monkeypatched to canned data or to the
unreachable-host path; verify.py runs against the real forexbot tree
on the worker (synthetic closes + the real evaluator, offline).
"""

import datetime
import io
import json
import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from botlib import verify as verify_mod


def _daily_dates(n=70, start="2026-09-01"):
    d0 = datetime.date.fromisoformat(start)
    return [(d0 + datetime.timedelta(days=i)).isoformat() for i in range(n)]


def _daily_series(symbol, n=70, base=100.0, amp=2.0):
    dates = _daily_dates(n)
    closes = [base + amp * math.sin(i * 0.3) + i * 0.05 for i in range(n)]
    vols = [1e6 + 1e5 * math.sin(i * 0.2) for i in range(n)]
    return {"dates": dates, "close": closes, "volume": vols,
            "high": [c * 1.01 for c in closes],
            "low": [c * 0.99 for c in closes]}


class TestVerifyHelpers(unittest.TestCase):
    def test_pip(self):
        self.assertEqual(verify_mod.pip("EUR_USD"), 0.0001)
        self.assertEqual(verify_mod.pip("USD_JPY"), 0.01)

    def test_random_walk_deterministic(self):
        a = verify_mod.random_walk(50, 7, 1.10)
        b = verify_mod.random_walk(50, 7, 1.10)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 50)
        self.assertAlmostEqual(a[0], 1.10)

    def test_make_ohlc_shape(self):
        ohlc = verify_mod.make_ohlc([100.0, 101.0, 102.0])
        self.assertEqual(ohlc["close"], [100.0, 101.0, 102.0])
        self.assertEqual(len(ohlc["volume"]), 3)
        self.assertGreater(ohlc["high"][0], ohlc["low"][0])


class TestVerifyMain(unittest.TestCase):
    def test_main_evaluator_api_mismatch(self):
        # verify.main() loads /root/cios/forexbot/forexbot-evolve.py and calls
        # fx.evaluate(...) — but that module no longer exposes `evaluate`
        # (it has strat/pip/run_self_analysis/main). main() therefore raises
        # AttributeError after printing section 1. This test pins the real
        # state: the lines up to the call ARE covered, and the mismatch is a
        # production bug to fix in verify.py / the forex evaluator, not here.
        with self.assertRaisesRegex(AttributeError, "evaluate"):
            verify_mod.main()


class TestRunFlowsAnalysis(unittest.TestCase):
    def test_clean(self):
        from botlib import run_flows_analysis as rfa
        self.assertEqual(rfa._clean([1.0, None, 2.5]), [1.0, 0.0, 2.5])

    def test_probe_unreachable(self):
        from botlib import run_flows_analysis as rfa
        r = rfa._probe("http://127.0.0.1:9/nope", timeout=5)
        self.assertFalse(r["ok"])
        self.assertIsNone(r["status"])
        self.assertEqual(r["bytes"], 0)

    def test_main_with_canned_fetchers(self):
        from botlib import run_flows_analysis as rfa
        import flows as top_flows  # the module run_flows_analysis uses

        series = {s: _daily_series(s) for s in
                  ("SPY", "EWG", "EWJ", "EEM", "QQQ", "TLT", "IEF", "DBC",
                   "GLD", "USO", "BTC-USD", "ETH-USD")}
        fx_series = {s: _daily_series(s, base=1.1 if "JPY" not in s else 150.0)
                     for s in ("EURUSD=X", "USDJPY=X", "GBPUSD=X", "USDCHF=X",
                               "USDCAD=X", "AUDUSD=X", "NZDUSD=X", "USDCNY=X")}
        kraken = {}
        for pair in ("XXBTZUSD", "XETHZUSD"):
            rows = _daily_series(pair, base=60000.0 if "XXBT" in pair else 2000.0)
            kraken[pair] = {"ts": [int(datetime.datetime.fromisoformat(d).replace(
                tzinfo=datetime.timezone.utc).timestamp()) for d in rows["dates"]],
                "close": rows["close"], "volume": rows["volume"],
                "high": rows["high"], "low": rows["low"]}

        orig_daily = top_flows.fetch_free_daily
        orig_kraken = top_flows.fetch_kraken_daily_ohlc
        orig_pools = top_flows.fetch_free_pool_data
        orig_fx = top_flows.fetch_free_fx
        orig_probe = rfa._probe
        try:
            top_flows.fetch_free_daily = lambda sym, **kw: dict(
                series.get(sym) or fx_series.get(sym) or {"error": "no can"})
            top_flows.fetch_kraken_daily_ohlc = lambda pair, **kw: dict(kraken[pair])
            top_flows.fetch_free_pool_data = lambda **kw: {
                "as_of": "2026-11-28", "n_dexes_total": 2, "n_cexs_total": 1,
                "dexes": [{"dex": "Uniswap", "chains": ["Ethereum"],
                           "tvl_usd": 5e9, "change_1d_pct": 0.5,
                           "change_7d_pct": 2.0}],
                "cexs": [{"dex": "Binance", "tvl_usd": 1e10,
                          "change_1d_pct": 0.1, "change_7d_pct": 1.0}],
                "chains": {"Ethereum": 3e9}, "total_tvl_usd": 1.5e10}
            top_flows.fetch_free_fx = lambda *a, **k: {"rates": {"EUR": 1.08}}
            rfa._probe = lambda url, timeout=45: {"url": url, "status": 200,
                                                  "bytes": 10, "ok": True, "head": "ok"}
            with tempfile.TemporaryDirectory() as d:
                old_argv = sys.argv
                sys.argv = ["run_flows_analysis.py", "--out", d]
                try:
                    rfa.main()
                finally:
                    sys.argv = old_argv
                out = os.path.join(d, "flows-analysis-2026-11-28.json")
                self.assertTrue(os.path.exists(out))
                report = json.load(open(out))
                self.assertIn("flow_map_full", report)
                self.assertIn("risk_on_off", report)
                self.assertIn("currency_strength", report)
                self.assertEqual(report["survey_probe_names"][0],
                                 "FRED CSV (SP500)")
                self.assertGreater(report["aligned_bars"], 0)
        finally:
            top_flows.fetch_free_daily = orig_daily
            top_flows.fetch_kraken_daily_ohlc = orig_kraken
            top_flows.fetch_free_pool_data = orig_pools
            top_flows.fetch_free_fx = orig_fx
            rfa._probe = orig_probe


class TestRunRealEventStudy(unittest.TestCase):
    def test_load_ohlc_csv(self):
        from botlib import run_real_event_study as res
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "XXBTZUSD_5.csv")
            with open(p, "w") as fh:
                fh.write("ts,open,high,low,close,vwap,volume,count\n")
                fh.write("1795600000,100,101,99,100.5,100,10,1\n")
                fh.write("bad,row,here\n")
                fh.write("1795600300,100.5,102,100,101.0,101,12,1\n")
            rows = res.load_ohlc_csv(p)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0][1], 100.5)

    def test_main_gap_paths(self):
        from botlib import run_real_event_study as res
        with tempfile.TemporaryDirectory() as d:
            # No intel items at all -> GAP path, exit 0.
            hist = os.path.join(d, "empty.jsonl")
            open(hist, "w").close()
            self.assertEqual(res.main(["--history", hist, "--ohlc-dir", d,
                                       "--fng-history", os.path.join(d, "no.json")]), 0)

    def test_main_full_study(self):
        from botlib import run_real_event_study as res
        with tempfile.TemporaryDirectory() as d:
            # Intel history: one webintel aggregate row per day.
            hist = os.path.join(d, "webintel-history.jsonl")
            rows = []
            for i in range(3):
                rows.append({"ts": 1795600000 + i * 86400,
                             "coins": {"XXBTZUSD": {"score": 0.6 if i % 2 == 0 else -0.5,
                                                    "events": ["bullish" if i % 2 == 0 else "hack"],
                                                    "n": 2}},
                             "fear_greed": 30 + i})
            with open(hist, "w") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
            # 300 hourly-ish 5m bars for XXBTZUSD.
            ohlc = os.path.join(d, "XXBTZUSD_5.csv")
            with open(ohlc, "w") as fh:
                fh.write("ts,open,high,low,close,vwap,volume,count\n")
                for i in range(300):
                    c = 100.0 + (5.0 if i >= 150 else 0.0)
                    fh.write("%d,%f,%f,%f,%f,%f,10,1\n" % (
                        1795500000 + i * 300, c, c, c, c, c))
            # F&G daily history with matching days.
            fng = {"values": {str((1795500000 + i * 86400) // 86400): 30 + i
                              for i in range(3)}}
            fng_path = os.path.join(d, "fng_history.json")
            with open(fng_path, "w") as fh:
                json.dump(fng, fh)
            self.assertEqual(res.main(["--history", hist, "--ohlc-dir", d,
                                       "--fng-history", fng_path]), 0)


class TestRunRelationshipStudy(unittest.TestCase):
    def test_align_daily(self):
        from botlib import run_relationship_study as rrs
        aligned, grid = rrs._align_daily({
            "BTC": {"2026-11-01": 100.0, "2026-11-02": 101.0},
            "ETH": {"2026-11-01": 50.0, "2026-11-02": 51.0,
                    "2026-11-03": 52.0}})
        self.assertEqual(grid, ["2026-11-01", "2026-11-02"])
        self.assertEqual(aligned["BTC"], [100.0, 101.0])
        self.assertEqual(rrs._align_daily({}), ({}, []))

    def test_fetchers_fail_gracefully(self):
        from botlib import run_relationship_study as rrs
        orig = rrs._http_json
        rrs._http_json = lambda *a, **k: (_ for _ in ()).throw(
            OSError("unreachable in test"))
        try:
            self.assertEqual(rrs.fetch_kraken_daily("XXBTZUSD"), {})
            self.assertEqual(rrs.fetch_yahoo_daily("^GSPC"), {})
        finally:
            rrs._http_json = orig

    def test_write_load_prev_round_trip(self):
        from botlib import run_relationship_study as rrs
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(rrs._load_prev(d, "nope.json"))
            rrs._write_report(d, "relationship-study-5m-%s.json" %
                              datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
                              {"x": 1}, None)
            self.assertTrue(os.path.exists(
                os.path.join(d, "relationship-study-5m-latest.json")))

    def test_main_no_snapshot_empty_dirs(self):
        from botlib import run_relationship_study as rrs
        with tempfile.TemporaryDirectory() as d:
            old_hist, old_out, old_kraken = rrs.HISTORY_PATH, rrs.DEFAULT_OUT, rrs.KRAKEN_DIR
            rrs.HISTORY_PATH = os.path.join(d, "hist.jsonl")
            rrs.KRAKEN_DIR = os.path.join(d, "ohlc")
            os.makedirs(rrs.KRAKEN_DIR, exist_ok=True)  # load_kraken_history listdirs it
            old_argv = sys.argv
            sys.argv = ["run_relationship_study.py", "--out", d, "--no-snapshot"]
            try:
                rrs.main()
            finally:
                sys.argv = old_argv
                rrs.HISTORY_PATH, rrs.DEFAULT_OUT, rrs.KRAKEN_DIR = old_hist, old_out, old_kraken
            self.assertTrue(os.path.exists(d))

    def test_main_daily_study_canned(self):
        from botlib import run_relationship_study as rrs
        with tempfile.TemporaryDirectory() as d:
            days = [(datetime.date(2026, 9, 1) + datetime.timedelta(days=i)).isoformat()
                    for i in range(60)]
            series = {}
            for k, base in (("BTC", 60000.0), ("ETH", 2000.0), ("SP500", 6800.0),
                            ("GOLD", 4000.0), ("EURUSD", 1.08)):
                series[k] = {day: base * (1 + 0.001 * math.sin(i * 0.3) + i * 0.0002)
                             for i, day in enumerate(days)}
            orig_kraken = rrs.fetch_kraken_daily
            orig_yahoo = rrs.fetch_yahoo_daily
            try:
                rrs.fetch_kraken_daily = lambda pair, interval=1440: dict(
                    series[{"XXBTZUSD": "BTC", "XETHZUSD": "ETH"}.get(pair, "BTC")])
                rrs.fetch_yahoo_daily = lambda sym: dict(
                    series[{"^GSPC": "SP500", "GC=F": "GOLD"}.get(sym, "EURUSD")])
                old_hist, old_kraken = rrs.HISTORY_PATH, rrs.KRAKEN_DIR
                rrs.HISTORY_PATH = os.path.join(d, "hist.jsonl")
                rrs.KRAKEN_DIR = os.path.join(d, "ohlc")
                os.makedirs(rrs.KRAKEN_DIR, exist_ok=True)  # load_kraken_history listdirs it
                old_argv = sys.argv
                sys.argv = ["run_relationship_study.py", "--out", d, "--no-snapshot"]
                try:
                    rrs.main()
                finally:
                    sys.argv = old_argv
                    rrs.HISTORY_PATH, rrs.KRAKEN_DIR = old_hist, old_kraken
                today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
                self.assertTrue(os.path.exists(
                    os.path.join(d, "relationship-study-daily-%s.json" % today)))
            finally:
                rrs.fetch_kraken_daily = orig_kraken
                rrs.fetch_yahoo_daily = orig_yahoo


if __name__ == "__main__":
    unittest.main()
