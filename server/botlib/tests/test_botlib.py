"""Unit tests for botlib — stdlib unittest only.

Run:  python3 tests/test_botlib.py        (from the botlib directory)
  or:  python3 -m unittest discover -s tests -v

Every indicator has at least one test against a HAND-COMPUTED value
(the expected numbers below were worked out by hand, not copied from
the implementation).  Also covered: the backtester (hand-computed trades
+ exact agreement with the forex arm's evaluator), the false-positive
gate (overfit rejection + honest verdict on a synthetic H4 EMA run),
the advanced math, the candidate sampler, the trials record, and
self-analysis.
"""

import math
import os
import random
import statistics
import sys
import tempfile
import unittest
import importlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from botlib import indicators as ind
from botlib import strategies as strat
from botlib import validate as val
from botlib import advanced as adv
from botlib import trials
from botlib import self_analysis as sa
# NB: `botlib.backtest` is the backtest *function* (exported in __init__),
# so import the module explicitly.
bt = importlib.import_module("botlib.backtest")


def approx(a, b, tol=1e-6):
    return a is not None and b is not None and abs(a - b) <= tol


def approx_list(got, want, tol=1e-6):
    assert len(got) == len(want), f"length {len(got)} != {len(want)}"
    for g, w in zip(got, want):
        if w is None:
            assert g is None, f"expected None, got {g}"
        else:
            assert approx(g, w, tol), f"expected {w}, got {g}"


def make_ohlc(closes, spread=0.02, volumes=None):
    closes = [float(c) for c in closes]
    n = len(closes)
    highs = [c + spread for c in closes]
    lows = [c - spread for c in closes]
    vols = volumes if volumes is not None else [100.0] * n
    return {"open": closes, "high": highs, "low": lows,
            "close": closes, "volume": vols}


def random_walk(n, seed=1, start=100.0, drift=0.0, vol=0.01):
    rng = random.Random(seed)
    out = [start]
    for _ in range(n - 1):
        out.append(out[-1] * math.exp(drift + rng.gauss(0, vol)))
    return out


class TestTrend(unittest.TestCase):
    def test_sma(self):
        approx_list(ind.sma([1, 2, 3, 4, 5], 3), [None, None, 2, 3, 4])

    def test_ema_seed(self):
        # k = 2/3: e0=10, e1=11*(2/3)+10*(1/3)=10.6667,
        # e2=12*(2/3)+10.6667*(1/3)=11.5556
        approx_list(ind.ema([10, 11, 12], 2),
                    [10, 10.6666667, 11.5555556], tol=1e-6)

    def test_wma(self):
        # (1*1+2*2+3*3)/6=14/6, (1*2+2*3+3*4)/6=20/6, (1*3+2*4+3*5)/6=26/6
        approx_list(ind.wma([1, 2, 3, 4, 5], 3),
                    [None, None, 14 / 6, 20 / 6, 26 / 6])

    def test_macd_line(self):
        # EMA2: [10, 10.6667, 11.5556]; EMA3: [10, 10.5, 11.25]
        m = ind.macd([10, 11, 12], fast=2, slow=3, signal=9)
        approx_list(m["macd"], [0, 0.1666667, 0.3055556], tol=1e-6)
        self.assertTrue(all(v is None for v in m["signal"]))

    def test_adx_strong_trend(self):
        # Steady uptrend, period 2, hand-computed Wilder smoothing:
        # +DI: [None, 40, 54.545, 60.87, 63.83]; ADX: [None, None, 100, 100, 100]
        h = [10, 11, 12, 13, 14]
        l = [9, 10, 11, 12, 13]
        c = [9.5, 10.5, 11.5, 12.5, 13.5]
        r = ind.adx(h, l, c, period=2)
        approx_list(r["plus_di"],
                    [None, 40.0, 54.5454545, 60.8695652, 63.8297872],
                    tol=1e-4)
        approx_list(r["adx"], [None, None, 100.0, 100.0, 100.0], tol=1e-6)
        self.assertTrue(all(v is not None and 0 <= v <= 100
                            for v in r["adx"] if v is not None))

    def test_ichimoku(self):
        h = [10, 12, 11, 13]
        l = [8, 9, 9, 10]
        c = [9, 11, 10, 12]
        r = ind.ichimoku(h, l, c, tenkan=2, kijun=3, senkou_b=3,
                         displacement=1)
        # tenkan: [None, 10, 10.5, 11]; kijun: [None, None, 10, 11]
        approx_list(r["tenkan"], [None, 10.0, 10.5, 11.0])
        approx_list(r["kijun"], [None, None, 10.0, 11.0])
        # senkou_a at i=3 is (tenkan[2]+kijun[2])/2 = 10.25
        self.assertAlmostEqual(r["senkou_a"][3], 10.25)
        # chikou at i is close[i-1]
        self.assertEqual(r["chikou"][2], 11.0)

    def test_parabolic_sar(self):
        # Steady rise; hand-computed: [9.0, 9.0, 9.0, 9.18]
        h = [10, 11, 12, 13]
        l = [9, 10, 11, 12]
        c = [9.5, 10.5, 11.5, 12.5]
        approx_list(ind.parabolic_sar(h, l, c),
                    [9.0, 9.0, 9.0, 9.18], tol=1e-6)


class TestMomentum(unittest.TestCase):
    def test_rsi_investopedia(self):
        # Classic Investopedia 14-period example; first RSI = 70.46.
        closes = [44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10,
                  45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28,
                  46.28, 46.00, 46.03, 46.41, 46.22, 46.16, 46.07]
        r = ind.rsi(closes, 14)
        self.assertTrue(all(v is None for v in r[:14]))
        self.assertAlmostEqual(r[14], 70.46, delta=0.5)

    def test_stochastic(self):
        h = [10, 12, 11]
        l = [8, 9, 9]
        c = [9, 11, 10]
        s = ind.stochastic(h, l, c, k_period=3, d_period=2)
        # %K[2] = 100*(10-8)/(12-8) = 50
        self.assertEqual(s["k"][:2], [None, None])
        self.assertAlmostEqual(s["k"][2], 50.0)

    def test_williams_r(self):
        h = [10, 12, 11]
        l = [8, 9, 9]
        c = [9, 11, 10]
        w = ind.williams_r(h, l, c, period=3)
        self.assertAlmostEqual(w[2], -50.0)

    def test_roc(self):
        approx_list(ind.roc([10, 11, 12], 2), [None, None, 20.0])

    def test_cci(self):
        # TP = [9, 10, 11]; mean 10, mean deviation 2/3,
        # CCI = (11-10)/(0.015 * 2/3) = 100
        h = [10, 11, 12]
        l = [8, 9, 10]
        c = [9, 10, 11]
        self.assertAlmostEqual(ind.cci(h, l, c, period=3)[2], 100.0)


class TestVolatility(unittest.TestCase):
    def test_bollinger(self):
        # closes 1..5, period 5: mean 3, pstdev sqrt(2); upper 3+2*sqrt2
        b = ind.bollinger([1, 2, 3, 4, 5, 6], period=5, num_std=2.0)
        self.assertAlmostEqual(b["middle"][4], 3.0)
        self.assertAlmostEqual(b["upper"][4], 3 + 2 * math.sqrt(2))
        self.assertAlmostEqual(b["lower"][4], 3 - 2 * math.sqrt(2))
        self.assertIsNone(b["middle"][3])

    def test_atr(self):
        # TR = [1, 1.5, 2]; ATR[1] = 1.25 (mean of first 2);
        # ATR[2] = 1.25 - 1.25/2 + 2/2 = 1.625 (Wilder)
        h = [10, 11, 12]
        l = [9, 9.5, 10]
        c = [9.5, 10.5, 11]
        approx_list(ind.atr(h, l, c, period=2),
                    [None, 1.25, 1.625], tol=1e-6)

    def test_keltner(self):
        # EMA2 closes [10, 10.6667, 11.5556]; ATR2 [None, 1.25, 1.375]
        # (TR=[1,1.5,1.5]; ATR[2]=1.25-1.25/2+1.5/2=1.375, Wilder)
        # upper[1]=11.9167, upper[2]=12.9306
        h = [10.5, 11.5, 12.5]
        l = [9.5, 10.5, 11.5]
        c = [10, 11, 12]
        k = ind.keltner(h, l, c, period=2, atr_period=2, multiplier=1.0)
        self.assertAlmostEqual(k["upper"][1], 10.6666667 + 1.25, places=5)
        self.assertAlmostEqual(k["upper"][2], 11.5555556 + 1.375, places=5)

    def test_donchian(self):
        h = [10, 12, 11]
        l = [8, 9, 9]
        d = ind.donchian(h, l, period=2)
        self.assertEqual(d["upper"][1:], [12, 12])
        self.assertEqual(d["lower"][1:], [8, 9])
        self.assertAlmostEqual(d["middle"][2], 10.5)

    def test_historical_volatility(self):
        # log returns exactly +0.01, -0.01 -> pstdev 0.01;
        # annualised = 0.01 * sqrt(252) = 0.158745...
        closes = [100.0, 100.0 * math.exp(0.01), 100.0]
        hv = ind.historical_volatility(closes, period=2, trading_days=252)
        self.assertAlmostEqual(hv[2], 0.01 * math.sqrt(252), places=6)
        # flat series -> zero volatility
        hv0 = ind.historical_volatility([100.0] * 5, period=2)
        self.assertEqual(hv0[2], 0.0)


class TestVolume(unittest.TestCase):
    def test_obv(self):
        self.assertEqual(ind.obv([10, 11, 10, 12], [100, 200, 150, 300]),
                         [100, 300, 150, 450])

    def test_vwap(self):
        h = [10, 11]
        l = [9, 10]
        c = [9.5, 10.5]
        v = [100, 200]
        w = ind.vwap(h, l, c, v)
        self.assertAlmostEqual(w[0], 9.5)
        self.assertAlmostEqual(w[1], (950 + 2100) / 300)

    def test_accumulation_distribution(self):
        # MFM = 1 on both bars -> AD = 100, then 100+200 = 300
        h = [10, 11]
        l = [9, 10]
        c = [10, 11]
        v = [100, 200]
        self.assertEqual(ind.accumulation_distribution(h, l, c, v),
                         [100, 300])


class TestSupportResistance(unittest.TestCase):
    def test_fibonacci(self):
        f = ind.fibonacci_retracements(100, 50)
        self.assertAlmostEqual(f["38.2"], 80.9)
        self.assertAlmostEqual(f["61.8"], 69.1)
        self.assertAlmostEqual(f["50.0"], 75.0)
        self.assertAlmostEqual(f["161.8"], 130.9)
        self.assertAlmostEqual(f["127.2"], 113.6)

    def test_pivot_points(self):
        p = ind.pivot_points(110, 90, 100)
        self.assertEqual(p, {"pivot": 100.0, "r1": 110.0, "s1": 90.0,
                             "r2": 120.0, "s2": 80.0,
                             "r3": 130.0, "s3": 70.0})


class TestStatistical(unittest.TestCase):
    def test_rolling_correlation(self):
        self.assertAlmostEqual(
            ind.rolling_correlation([1, 2, 3], [2, 4, 6], period=3)[2], 1.0)
        self.assertAlmostEqual(
            ind.rolling_correlation([1, 2, 3], [6, 4, 2], period=3)[2], -1.0)

    def test_zscore(self):
        # mean 3, pstdev sqrt(2): z[4] = (5-3)/sqrt(2) = 1.41421
        z = ind.zscore([1, 2, 3, 4, 5], period=5)
        self.assertAlmostEqual(z[4], math.sqrt(2))

    def test_volatility_regime(self):
        # Rising ATRs: each bar is the window max -> 'high'.
        atrs = [float(i) for i in range(1, 101)]
        r = ind.volatility_regime(atrs, period=10)
        self.assertEqual(r["regime"][99], "high")
        # Falling ATRs: each bar is the window min -> 'low'.
        falling = [float(i) for i in range(100, 0, -1)]
        r2 = ind.volatility_regime(falling, period=10)
        self.assertEqual(r2["regime"][99], "low")

    def test_trend_vs_range(self):
        self.assertEqual(ind.trend_vs_range([None, 30, 10]),
                         [None, "trend", "range"])

    def test_hurst_random_walk(self):
        rw = random_walk(2000, seed=42, vol=0.01)
        h = ind.hurst(rw)
        self.assertTrue(0.35 < h < 0.65, f"RW Hurst {h}")

    def test_hurst_trending(self):
        # Strongly trending = persistent returns: AR(1) returns with
        # phi=0.8 and positive drift -> Hurst well above 0.5.
        rng = random.Random(7)
        rets = []
        r = 0.0
        for _ in range(2000):
            r = 0.8 * r + rng.gauss(0.005, 0.01)
            rets.append(r)
        prices = [100.0]
        for ret in rets:
            prices.append(prices[-1] * math.exp(ret))
        h = ind.hurst(prices)
        self.assertTrue(h > 0.6, f"trending Hurst {h}")

    def test_cointegration_detects_pair(self):
        rng = random.Random(1)
        x = [100.0]
        for _ in range(199):
            x.append(x[-1] + rng.gauss(0, 1))
        y = [2 * v + rng.gauss(0, 1) for v in x]
        res = ind.cointegration(x, y)
        self.assertAlmostEqual(res["hedge_ratio"], 2.0, delta=0.15)
        self.assertTrue(res["cointegrated_5pct"],
                        f"ADF {res['adf_statistic']} vs "
                        f"{res['critical_values']}")
        # Residuals are near-white-noise: half-life ~0 (immediate).
        self.assertIsNotNone(res["half_life"])
        self.assertLess(res["half_life"], 10)

    def test_cointegration_rejects_independent_walks(self):
        rng = random.Random(3)
        a = [100.0]
        b = [50.0]
        for _ in range(199):
            a.append(a[-1] + rng.gauss(0, 1))
            b.append(b[-1] + rng.gauss(0, 1))
        res = ind.cointegration(a, b)
        self.assertFalse(res["cointegrated_5pct"],
                         f"ADF {res['adf_statistic']} vs "
                         f"{res['critical_values']}")


class TestBacktest(unittest.TestCase):
    def test_hand_computed_trades(self):
        closes = [100, 101, 102, 101, 100, 99, 100, 101]
        signals = [0, 1, 1, 1, 0, -1, -1, 0]
        # long 101 -> 100 = -1; short 99 -> 101 = -2; total -3
        res = bt.backtest(closes, signals)
        self.assertEqual(res["n_trades"], 2)
        self.assertAlmostEqual(res["total_pnl"], -3.0)
        self.assertEqual(res["win_rate"], 0.0)
        self.assertEqual(res["trades"][0]["entry_idx"], 1)
        self.assertEqual(res["trades"][0]["exit_idx"], 4)
        self.assertEqual(res["trades"][1]["direction"], -1)

    def test_spread_charged_once_per_trade(self):
        closes = [100, 101, 102, 103]
        res = bt.backtest(closes, [0, 1, 1, 1],
                          cost={"spread_pips": 1.5, "pip_size": 0.0001})
        # gross +2 (101 -> 103), spread 0.00015 -> net 1.99985
        # gross pips 20000, net pips 20000 - 1.5 = 19998.5
        self.assertAlmostEqual(res["trades"][0]["gross"], 2.0)
        self.assertAlmostEqual(res["trades"][0]["cost"], 0.00015)
        self.assertAlmostEqual(res["total_pips"], 19998.5, places=2)

    def test_matches_forex_evaluator(self):
        """My backtester must agree EXACTLY with forexbot-evolve.evaluate
        on the same closes (same EMA seed, same start bar, same spread
        charge, same final-close rule)."""
        def evaluate(closes_by_pair, fast, slow, spread=1.5):
            def ema_ref(vals, n):
                k = 2.0 / (n + 1)
                out, s = [], None
                for v in vals:
                    s = v if s is None else v * k + s * (1 - k)
                    out.append(s)
                return out
            def pip(pair):
                return 0.01 if pair.endswith("_JPY") else 0.0001
            tot = gw = gl = 0.0
            trades = 0
            for pair, closes in closes_by_pair.items():
                ef = ema_ref(closes, fast)
                es = ema_ref(closes, slow)
                pos, entry = 0, None
                for i in range(slow + 1, len(closes)):
                    sig = 1 if ef[i] > es[i] else -1
                    if pos == 0:
                        pos, entry = sig, closes[i]
                    elif sig != pos:
                        net = pos * (closes[i] - entry) / pip(pair) - spread
                        tot += net
                        trades += 1
                        if net > 0:
                            gw += net
                        else:
                            gl += -net
                        pos, entry = sig, closes[i]
                if pos != 0:
                    net = pos * (closes[-1] - entry) / pip(pair) - spread
                    tot += net
                    trades += 1
                    if net > 0:
                        gw += net
                    else:
                        gl += -net
            return trades, tot, gw / gl if gl else float("inf")

        pairs = {"EUR_USD": random_walk(400, seed=11, start=1.10, vol=0.004),
                 "USD_JPY": random_walk(400, seed=12, start=150.0, vol=0.004)}
        ref_trades, ref_pips, ref_pf = evaluate(pairs, 12, 26)
        tot_pips = 0.0
        tot_trades = 0
        gw = gl = 0.0
        for pair, closes in pairs.items():
            pip = 0.01 if pair.endswith("_JPY") else 0.0001
            sig = strat.make_strategy("ema_cross", fast=12, slow=26)(
                make_ohlc(closes))
            res = bt.backtest(closes, sig,
                              cost={"spread_pips": 1.5, "pip_size": pip})
            tot_trades += res["n_trades"]
            tot_pips += res["total_pips"]
            gw += sum(t["net"] for t in res["trades"] if t["net"] > 0) / pip
            gl += sum(-t["net"] for t in res["trades"] if t["net"] <= 0) / pip
        self.assertEqual(tot_trades, ref_trades)
        self.assertAlmostEqual(tot_pips, ref_pips, places=6)
        self.assertAlmostEqual(gw / gl if gl else float("inf"), ref_pf,
                               places=6)


class TestStrategies(unittest.TestCase):
    def test_ema_cross_signals(self):
        closes = list(range(1, 61))
        sig = strat.make_strategy("ema_cross", fast=2, slow=5)(
            make_ohlc(closes))
        self.assertEqual(len(sig), 60)
        self.assertEqual(sig[:6], [0] * 6)
        self.assertTrue(all(s in (1, -1) for s in sig[6:]))

    def test_registry_and_make_strategy(self):
        for name in strat.REGISTRY:
            fn = strat.make_strategy(name)
            self.assertTrue(callable(fn))
        with self.assertRaises(KeyError):
            strat.make_strategy("no_such_strategy")

    def test_combine_signals(self):
        out = strat.combine_signals([[1, 1, -1], [1, -1, -1]])
        self.assertEqual(out, [1, 0, -1])
        out2 = strat.combine_signals([[1, 1, -1], [1, -1, -1]],
                                     weights=[2.0, 1.0])
        self.assertEqual(out2, [1, 1, -1])
        with self.assertRaises(ValueError):
            strat.combine_signals([[1, 2], [1]])

    def test_composite_strategy(self):
        fn = strat.composite_strategy(
            "test-comp",
            [(strat.make_strategy("ema_cross", fast=3, slow=6), 1.0),
             (strat.make_strategy("rsi_mean_reversion"), 1.0)])
        self.assertEqual(fn.factory, "composite")
        sig = fn(make_ohlc(random_walk(120, seed=5)))
        self.assertEqual(len(sig), 120)
        self.assertTrue(all(s in (-1, 0, 1) for s in sig))

    def test_pairs_zscore_needs_close2(self):
        fn = strat.make_strategy("pairs_zscore")
        with self.assertRaises(ValueError):
            fn(make_ohlc([100.0] * 50))

    def test_pairs_zscore_on_cointegrated_pair(self):
        rng = random.Random(9)
        x = [100.0]
        for _ in range(199):
            x.append(x[-1] + rng.gauss(0, 1))
        y = [2 * v + rng.gauss(0, 1) for v in x]
        ohlc = make_ohlc(x)
        ohlc["close2"] = y
        sig = strat.make_strategy("pairs_zscore", lookback=20)(ohlc)
        self.assertEqual(len(sig), 200)
        self.assertTrue(any(s != 0 for s in sig))


class TestSampleCandidates(unittest.TestCase):
    def test_excludes_all_tried_ema_variants(self):
        # "All" EMA variants: every (fast, slow) in the sampler's ranges
        # with slow > fast.  With those exhausted the sampler must return
        # no EMA candidates at all.
        tried = [{"family": "ema_cross",
                  "params": {"fast": f, "slow": s}}
                 for f in range(3, 21) for s in range(21, 61) if s > f]
        got = strat.sample_candidates(
            families=["ema_cross", "macd_trend"], rng=random.Random(1),
            tried=tried, n=6)
        self.assertEqual(len(got), 6)
        self.assertTrue(all(c["family"] != "ema_cross" for c in got),
                        f"got EMA candidates despite exhaustive tried: {got}")

    def test_biases_away_from_dominant_failed_family(self):
        tried = ([{"family": "macd_trend",
                   "params": {"fast": 12, "slow": 26, "signal": 9}}] * 100
                 + [{"family": "ema_cross",
                     "params": {"fast": 12, "slow": 26}}] * 10)
        got = strat.sample_candidates(rng=random.Random(2), tried=tried,
                                      n=200)
        counts = {}
        for c in got:
            counts[c["family"]] = counts.get(c["family"], 0) + 1
        # macd dominated the failures (>50%); it must be under-sampled.
        self.assertLess(counts.get("macd_trend", 0), 0.20 * len(got))

    def test_composites_appear(self):
        got = strat.sample_candidates(rng=random.Random(3), n=200)
        comps = [c for c in got if c["family"] == "composite"]
        self.assertTrue(len(comps) > 0, "no composite in 200 samples")
        for c in comps:
            fams = [x["family"] for x in c["components"]]
            self.assertEqual(len(set(fams)), 2)

    def test_seed_reproducible(self):
        a = strat.sample_candidates(rng=42, n=6)
        b = strat.sample_candidates(rng=42, n=6)
        self.assertEqual(a, b)


class TestValidate(unittest.TestCase):
    def _seven_majors(self, seed=21, n=400):
        pairs = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF",
                 "AUD_USD", "USD_CAD", "NZD_USD"]
        starts = [1.10, 150.0, 1.27, 0.88, 0.65, 1.36, 0.60]
        return {p: make_ohlc(random_walk(n, seed=seed + i, start=s,
                                         vol=0.004))
                for i, (p, s) in enumerate(zip(pairs, starts))}

    def test_rejects_overfit_strategy(self):
        # Cherry-picked strategy: longs ONLY bars 5..10 of one asset,
        # where the data has a single engineered up-move.  In-sample it
        # wins; out-of-sample it does nothing.  The gate must reject it.
        closes = [100.0] * 200
        for i in range(5, 11):
            closes[i] = 100.0 + (i - 4) * 2.0  # +2/bar engineered move
        for i in range(11, 200):
            closes[i] = 112.0  # flat afterwards
        # Single asset: in the OOS slice the strategy re-trades bars 5..10
        # of the flat slice, so OOS net is just the spread it pays (<= 0).
        data = {"EUR_USD": make_ohlc(closes)}

        def cherry_pick(ohlc):
            sig = [0] * len(ohlc["close"])
            for i in range(5, 11):
                sig[i] = 1
            return sig
        cherry_pick.factory = "cherry_pick"
        cherry_pick.params = {}

        res = val.validate_strategy(
            data, cherry_pick,
            cost={"spread_pips": 1.5, "pip_size": 0.0001})
        print("\nOVERFIT REJECTION:", res["pass"], res["reasons"])
        self.assertFalse(res["pass"])
        self.assertTrue(any("too few trades" in r for r in res["reasons"]))
        self.assertTrue(any("out-of-sample" in r for r in res["reasons"]))

    def test_h4_ema_honest_verdict(self):
        # Synthetic 7-major H4-like data: the verdict is whatever it is —
        # the test asserts the report is complete and honest, not a pass.
        data = self._seven_majors()
        fn = strat.make_strategy("ema_cross", fast=12, slow=26)
        res = val.validate_strategy(
            data, fn, cost={"spread_pips": 1.5, "pip_size": 0.0001},
            costs_by_asset={"USD_JPY": {"spread_pips": 1.5,
                                        "pip_size": 0.01}})
        print("\nH4 EMA (synthetic) verdict:", res["pass"], res["reasons"])
        self.assertIn("pass", res)
        self.assertIn("reasons", res)
        self.assertIn("details", res)
        for key in ("full", "out_of_sample", "walk_forward",
                    "multiple_testing", "split_half", "volatility_regimes",
                    "parameter_perturbation", "doubled_costs"):
            self.assertIn(key, res["details"])
        self.assertGreater(res["details"]["full"]["n_trades"], 0)


class TestAdvanced(unittest.TestCase):
    def test_garch_forecast_matches_recursion(self):
        rets = [0.01, -0.02, 0.015, -0.005, 0.02, -0.01, 0.008, -0.012,
                0.018, -0.007, 0.011, -0.003, 0.009, -0.014, 0.006,
                -0.009, 0.013, -0.004, 0.007, -0.011]
        fit = adv.garch_fit(rets)
        self.assertLess(fit["alpha"] + fit["beta"], 1.0)
        self.assertGreater(fit["omega"], 0)
        # hand-computed one-step recursion from the fitted params
        manual = (fit["omega"] + fit["alpha"] * rets[-1] ** 2
                  + fit["beta"] * fit["sigma2"][-1])
        self.assertAlmostEqual(adv.garch_forecast(fit, rets[-1]), manual,
                               places=12)

    def test_ewma_hand_computed(self):
        # var = pvariance([0.01,-0.02,0.015]) = 0.0002388889
        # lam=0.5: out[1]=0.5*var+0.5*0.01^2=0.0001694444
        #          out[2]=0.5*out[1]+0.5*0.02^2=0.0002847222
        out = adv.ewma_volatility([0.01, -0.02, 0.015], lam=0.5)
        self.assertAlmostEqual(out[0], 0.0002388889, places=9)
        self.assertAlmostEqual(out[1], 0.0001694444, places=9)
        self.assertAlmostEqual(out[2], 0.0002847222, places=9)

    def test_forecast_volatility(self):
        closes = random_walk(500, seed=77, vol=0.01)
        g = adv.forecast_volatility(closes, method="garch")
        e = adv.forecast_volatility(closes, method="ewma")
        self.assertTrue(0 < g < 0.1, f"garch vol {g}")
        self.assertTrue(0 < e < 0.1, f"ewma vol {e}")

    def test_detect_regimes(self):
        # Strong uptrend: ADX high -> 'trend' labels appear
        closes = [100 + 0.3 * i for i in range(200)]
        ohlc = make_ohlc(closes, spread=0.05)
        labels = adv.detect_regimes(ohlc)
        self.assertEqual(len(labels), 200)
        self.assertIn("trend", labels)
        self.assertTrue(all(l in ("trend", "range", "high-vol", None)
                            for l in labels))

    def test_regime_persistence(self):
        r = adv.regime_persistence(["trend", "trend", "range", "range",
                                    "range", "trend"])
        self.assertEqual(r["counts"][("trend", "trend")], 1)
        self.assertEqual(r["counts"][("range", "range")], 2)
        self.assertAlmostEqual(r["persistence"]["trend"], 0.5)
        self.assertAlmostEqual(r["persistence"]["range"], 2 / 3)

    def test_kelly(self):
        # 60% win, 1:1 payoff -> full Kelly 0.2
        self.assertAlmostEqual(adv.kelly_fraction(0.6, 1.0), 0.2)
        self.assertAlmostEqual(adv.kelly_fraction(0.6, 1.0, fraction=0.5),
                               0.1)
        # 90% win, 5:1 -> 0.88, capped at 0.25
        self.assertAlmostEqual(adv.kelly_fraction(0.9, 5.0), 0.25)
        # no edge -> 0
        self.assertEqual(adv.kelly_fraction(0.4, 1.0), 0.0)

    def test_risk_of_ruin(self):
        # p=0.55, b=1, risk 10%/trade (N=10 units), edge=0.1:
        # ((1-0.1)/(1+0.1))^10 = (9/11)^10 = 0.13429...
        self.assertAlmostEqual(
            adv.risk_of_ruin(0.55, 1.0, 0.10), (9 / 11) ** 10, places=4)
        # no edge -> certain ruin
        self.assertEqual(adv.risk_of_ruin(0.4, 1.0, 0.05), 1.0)

    def test_ou_half_life(self):
        # AR(1) with rho=0.9, mu=100: half-life = -ln2/ln(0.9) = 6.58
        rng = random.Random(7)
        x = [100.0]
        for _ in range(1999):
            x.append(100 + 0.9 * (x[-1] - 100) + rng.gauss(0, 1))
        hl = adv.ou_half_life(x)
        self.assertIsNotNone(hl)
        self.assertAlmostEqual(hl, -math.log(2) / math.log(0.9), delta=1.5)
        # Pure random walk: no mean reversion -> None or very large
        rw = random_walk(2000, seed=8, vol=0.01)
        self.assertTrue(adv.ou_half_life(rw) is None
                        or adv.ou_half_life(rw) > 50)


class TestTrials(unittest.TestCase):
    def test_record_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "trials.jsonl")
            self.assertEqual(trials.load_trials(path), [])
            spec = {"family": "ema_cross",
                    "params": {"fast": 12, "slow": 26}}
            res = {"pass": False, "reasons": ["too few trades"],
                   "details": {"full": {"n_trades": 5, "net": 1.5,
                                        "profit_factor": 1.1}}}
            trials.record_trial(path, spec, res)
            trials.record_trial(
                path, {"family": "rsi_mean_reversion",
                       "params": {"period": 14}},
                {"pass": True, "reasons": [], "details": {}})
            loaded = trials.load_trials(path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0]["family"], "ema_cross")
            self.assertEqual(loaded[0]["params"], {"fast": 12, "slow": 26})
            self.assertFalse(loaded[0]["pass"])
            self.assertEqual(loaded[0]["reasons"], ["too few trades"])
            self.assertEqual(loaded[0]["metrics"]["n_trades"], 5)
            self.assertTrue(loaded[1]["pass"])


class TestSelfAnalysis(unittest.TestCase):
    def _history(self):
        trades = []
        # Strategy A on EUR_USD: 15 wins of +10, 10 losses of -5
        for i in range(25):
            trades.append({"pair": "EUR_USD", "strategy": "ema_cross",
                           "direction": 1, "pnl": 10.0 if i < 15 else -5.0,
                           "regime": "trend" if i < 15 else "range",
                           "entry_idx": i})
        # Strategy B on GBP_USD: 25 losses of -4 (consistently losing)
        for i in range(25):
            trades.append({"pair": "GBP_USD", "strategy": "rsi_mean_rev",
                           "direction": -1, "pnl": -4.0,
                           "regime": "range", "entry_idx": 25 + i})
        return trades

    def test_breakdowns_match_hand_computed(self):
        rep = sa.analyze_trades(self._history())
        self.assertEqual(rep["overall"]["trades"], 50)
        # A: 15*10 - 10*5 = 100; B: -100; overall net 0
        self.assertAlmostEqual(rep["by_strategy"]["ema_cross"]["net"], 100.0)
        self.assertAlmostEqual(rep["by_strategy"]["ema_cross"]["win_rate"],
                               0.6)
        self.assertAlmostEqual(rep["by_strategy"]["rsi_mean_rev"]["net"],
                               -100.0)
        self.assertAlmostEqual(rep["by_pair"]["EUR_USD"]["net"], 100.0)
        self.assertAlmostEqual(rep["by_pair"]["GBP_USD"]["net"], -100.0)
        self.assertAlmostEqual(rep["overall"]["net"], 0.0)
        # profit factor: wins 150, losses 150 -> 1.0
        self.assertAlmostEqual(rep["overall"]["profit_factor"], 1.0)

    def test_by_regime_attribution(self):
        rep = sa.analyze_trades(self._history())
        # trend: 15 wins +10 = 150; range: 10*-5 + 25*-4 = -150
        self.assertAlmostEqual(rep["by_regime"]["trend"]["net"], 150.0)
        self.assertAlmostEqual(rep["by_regime"]["range"]["net"], -150.0)

    def test_by_regime_from_regimes_by_asset(self):
        trades = [{"asset": "EUR_USD", "strategy": "ema_cross",
                   "pnl": 5.0, "entry_idx": 10},
                  {"asset": "EUR_USD", "strategy": "ema_cross",
                   "pnl": -3.0, "entry_idx": 30}]
        regimes = {"EUR_USD": ["range"] * 20 + ["trend"] * 20}
        rep = sa.analyze_trades(trades, regimes_by_asset=regimes)
        self.assertAlmostEqual(rep["by_regime"]["range"]["net"], 5.0)
        self.assertAlmostEqual(rep["by_regime"]["trend"]["net"], -3.0)

    def test_drawdown_known_curve(self):
        trades = [{"pnl": p} for p in (10, -20, 10, -30, 5)]
        # equity: 0,10,-10,0,-30,-25; peak 10, trough -30 -> DD 40
        rep = sa.analyze_trades(trades)
        self.assertAlmostEqual(rep["drawdown"]["max_drawdown"], 40.0)
        self.assertEqual(rep["drawdown"]["worst_drawdown"]["depth"], 40.0)

    def test_compare_live_vs_backtest_flags_divergence(self):
        live = {"ema_cross": {"expectancy": 0.5, "win_rate": 0.30,
                              "profit_factor": 0.8}}
        bt_metrics = {"ema_cross": {"expectancy": 2.0, "win_rate": 0.60,
                                    "profit_factor": 1.5}}
        flags = sa.compare_live_vs_backtest(live, bt_metrics)
        metrics = {f["metric"] for f in flags}
        self.assertIn("win_rate", metrics)   # 30pp below backtest
        self.assertIn("profit_factor", metrics)  # 0.8 < 1.0 vs 1.5
        self.assertIn("net_per_trade", metrics)  # 0.5 < 50% of 2.0
        self.assertTrue(all(f["strategy"] == "ema_cross" for f in flags))

    def test_improvement_directives_drops_loser(self):
        rep = sa.analyze_trades(self._history())
        d = sa.improvement_directives(rep)
        self.assertIn("rsi_mean_rev", d["drop"])   # 25 trades, net -100
        self.assertNotIn("ema_cross", d["drop"])
        self.assertTrue(any("ema_cross" in f for f in d["focus"]))

    def test_improvement_directives_insufficient_data(self):
        rep = sa.analyze_trades([{"pnl": -5.0, "strategy": "x"}] * 5)
        d = sa.improvement_directives(rep)
        self.assertEqual(d["drop"], [])
        self.assertIn("insufficient live data", d["note"])

    def test_detect_failure_patterns(self):
        rep = sa.analyze_trades(self._history())
        pats = sa.detect_failure_patterns(rep)
        descs = " ".join(p["description"] for p in pats)
        self.assertIn("GBP_USD", descs)
        self.assertIn("rsi_mean_rev", descs)


if __name__ == "__main__":
    unittest.main(verbosity=2)
