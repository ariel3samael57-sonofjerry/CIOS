"""Tests for botlib/flows.py -- stdlib unittest only.

Run from /root/cios/botlib as:  python3 tests/test_flows.py
"""

"""Package-import mirror of test_flows.py: same scenarios, but importing the
modules as botlib.* so coverage.py attributes the executed lines
to the botlib package the gate measures. The original file is
untouched; this file only changes the imports."""


import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from botlib import flows

try:
    # strategies.py uses relative imports: import it as botlib.strategies.
    sys.path.insert(0, os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from botlib.strategies import REGISTRY as _REAL_REGISTRY
    from botlib.strategies import make_strategy as _make_strategy
    _HAS_REAL_REGISTRY = True
except ImportError:
    _REAL_REGISTRY = None
    _make_strategy = None
    _HAS_REAL_REGISTRY = False


class TestFlowProxy(unittest.TestCase):
    def test_hand_computed_sign_and_magnitude(self):
        # Bar 1: close in the upper quarter (CLV = +0.5).
        prices = [100.5, 90.0]
        highs = [101.0, 91.0]
        lows = [99.0, 89.0]
        volumes = [1000.0, 2000.0]
        out = flows.flow_proxy(prices, volumes, highs=highs, lows=lows)
        # bar1: typical=(101+99+100.5)/3=100.1667,
        #   CLV=((100.5-99)-(101-100.5))/2=+0.5
        #   -> 100.1667*1000*0.5 = 50083.33
        self.assertGreater(out[0], 0)
        self.assertAlmostEqual(out[0], 50083.3333333, places=2)

    def test_rising_vs_falling_bars(self):
        # Rising bar closes at high, falling bar closes at low.
        prices = [110.0, 90.0]
        highs = [110.0, 100.0]
        lows = [100.0, 90.0]
        volumes = [1000.0, 1000.0]
        out = flows.flow_proxy(prices, volumes, highs=highs, lows=lows)
        # bar1: typical=(110+100+110)/3=106.67, CLV=((110-100)-(110-110))/10=+1
        self.assertAlmostEqual(out[0], 106.6666667 * 1000.0, places=2)
        # bar2: typical=(100+90+90)/3=93.33, CLV=((90-90)-(100-90))/10=-1
        self.assertAlmostEqual(out[1], -93.3333333 * 1000.0, places=2)
        self.assertGreater(out[0], 0)
        self.assertLess(out[1], 0)

    def test_no_highs_uses_direction(self):
        out = flows.flow_proxy([100.0, 110.0, 105.0],
                               [10.0, 10.0, 10.0])
        self.assertEqual(out[0], 0.0)
        self.assertGreater(out[1], 0)   # up bar
        self.assertLess(out[2], 0)      # down bar

    def test_volume_already_in_currency(self):
        # Yahoo BTC-USD volume is USD, not coins: no price multiplier.
        out = flows.flow_proxy([60000.0], [1e9], highs=[61000.0],
                               lows=[59000.0], volume_is_currency=True)
        # CLV = ((60000-59000)-(61000-60000))/2000 = 0 -> use close at high
        out2 = flows.flow_proxy([61000.0], [1e9], highs=[61000.0],
                                lows=[59000.0], volume_is_currency=True)
        self.assertAlmostEqual(out2[0], 1e9, places=2)
        # Without the flag the typical price ((61000+59000+61000)/3)
        # multiplies the volume.
        out3 = flows.flow_proxy([61000.0], [1e9], highs=[61000.0],
                                lows=[59000.0], volume_is_currency=False)
        self.assertAlmostEqual(out3[0] / 1e9, 60333.3333333, places=4)


class TestFlowMap(unittest.TestCase):
    def test_two_market_rotation_ranking(self):
        # Market A bleeds every bar, market B gains every bar.
        fmap = flows.flow_map({"bonds": [-10.0] * 10, "equities": [15.0] * 10})
        self.assertEqual(fmap["markets"]["equities"]["rank"], 1)
        self.assertEqual(fmap["markets"]["bonds"]["rank"], 2)
        self.assertEqual(fmap["gainers"], ["equities"])
        self.assertEqual(fmap["losers"], ["bonds"])
        self.assertEqual(fmap["rotations"][0]["from_market"], "bonds")
        self.assertEqual(fmap["rotations"][0]["to_market"], "equities")
        self.assertAlmostEqual(fmap["rotations"][0]["magnitude"], 100.0)


class TestCorrelations(unittest.TestCase):
    def test_known_lag_two(self):
        # Market B's returns are driven by market A's flow lagged 2 bars.
        n = 60
        flow_a = [math.sin(i * 0.7) * 1e6 for i in range(n)]
        rets_b = [0.0] * n
        for t in range(2, n):
            rets_b[t] = flow_a[t - 2] * 1e-9  # +/-0.001 scale
        prices_b = [100.0]
        for r in rets_b[1:]:
            prices_b.append(prices_b[-1] * (1.0 + r))
        prices_a = [100.0 + 0.1 * i for i in range(n)]
        res = flows.cross_market_correlations(
            {"A": flow_a, "B": [0.0] * n},
            {"A": prices_a, "B": prices_b}, max_lag=5)
        leads = [d for d in res["leads"]
                 if d["from_market"] == "A" and d["to_market"] == "B"]
        self.assertEqual(len(leads), 1)
        self.assertEqual(leads[0]["best_lag"], 2)
        self.assertGreater(leads[0]["corr"], 0.9)

    def test_correlation_in_currency_flags_usd_only(self):
        # USD-denominated correlation is strong; in EUR terms it vanishes
        # because the EURUSD series is constructed to cancel it out.
        n = 40
        flow_a = [math.sin(i * 0.5) * 1e6 for i in range(n)]
        rets_b = [0.0] + [flow_a[t - 1] * 1e-9 for t in range(1, n)]
        prices_b = [100.0]
        for r in rets_b[1:]:
            prices_b.append(prices_b[-1] * (1.0 + r))
        # FX series = the price series itself, so re-denominated prices
        # are flat (100/100) -> correlation collapses.
        fx = list(prices_b)
        c_usd = flows._pearson(flow_a, flows.returns(prices_b))
        c_eur = flows.correlation_in_currency(flow_a, prices_b, fx, "EUR")
        self.assertGreater(abs(c_usd), 0.5)
        self.assertLess(abs(c_eur), 0.3)


class TestRiskOnOff(unittest.TestCase):
    def test_risk_on_vs_risk_off(self):
        on = flows.risk_on_off({"equities_us": [100.0] * 10,
                                "crypto_btc": [100.0] * 10,
                                "bonds_us_long": [-50.0] * 10,
                                "gold": [-50.0] * 10})
        self.assertEqual(on["label"], "risk-on")
        self.assertGreater(on["score"], 0.3)
        off = flows.risk_on_off({"equities_us": [-100.0] * 10,
                                 "crypto_btc": [-100.0] * 10,
                                 "bonds_us_long": [50.0] * 10,
                                 "gold": [50.0] * 10})
        self.assertEqual(off["label"], "risk-off")
        self.assertLess(off["score"], -0.3)
        self.assertTrue(-1.0 <= on["score"] <= 1.0)


class TestFlowSignals(unittest.TestCase):
    def test_expected_positions(self):
        # Sustained strong inflows after a flat baseline -> +1;
        # sustained outflows -> -1. (A perfectly constant series has
        # zero z-score by construction, so the test uses a step up.)
        inflow = [1e5] * 15 + [1e6] * 5
        sig = flows.flow_signals({"equities_us": inflow},
                                 [100.0] * 20, threshold=0.5,
                                 asset="equities_us", lookback=5)
        self.assertEqual(len(sig), 20)
        self.assertTrue(all(s in (1, 0) for s in sig))
        self.assertIn(1, sig)
        outflow = [-1e5] * 15 + [-1e6] * 5
        sig2 = flows.flow_signals({"equities_us": outflow},
                                  [100.0] * 20, threshold=0.5,
                                  asset="equities_us", lookback=5)
        self.assertIn(-1, sig2)
        flat = [0.0] * 20
        sig3 = flows.flow_signals({"equities_us": flat},
                                  [100.0] * 20, threshold=0.5,
                                  asset="equities_us", lookback=5)
        self.assertEqual(sig3, [0] * 20)

    def test_register_flow_strategies(self):
        registry = {}
        got = flows.register_flow_strategies(registry)
        self.assertIn("flow_momentum", registry)
        self.assertIn("flow_leader", registry)
        self.assertIn("flow_momentum", got)
        # Factories follow the strategies.py pattern: factory(**params)
        # -> generate_signals(ohlc), tagged with .factory/.params.
        fn = registry["flow_momentum"](threshold=0.5, lookback=5)
        self.assertEqual(fn.factory, "flow_momentum")
        self.assertEqual(fn.params["threshold"], 0.5)
        ohlc = {"close": [100.0] * 20,
                "flows": {"equities_us": [1e5] * 15 + [1e6] * 5}}
        sigs = fn(ohlc)
        self.assertEqual(len(sigs), 20)
        self.assertIn(1, sigs)

    @unittest.skipUnless(_HAS_REAL_REGISTRY,
                         "strategies.py REGISTRY not present")
    def test_register_into_real_registry(self):
        flows.register_flow_strategies(_REAL_REGISTRY)
        fn = _make_strategy("flow_momentum", threshold=0.5)
        self.assertEqual(fn.factory, "flow_momentum")
        ohlc = {"close": [100.0] * 20,
                "flows": {"equities_us": [1e5] * 15 + [1e6] * 5}}
        self.assertIn(1, fn(ohlc))


class TestCurrencyStrength(unittest.TestCase):
    def test_one_currency_strengthens_against_all(self):
        # JPY strengthens vs USD, EUR, GBP (all JPY pairs fall).
        fx = {
            "USDJPY": [150.0, 148.0, 146.0, 144.0, 142.0, 140.0],
            "EURJPY": [160.0, 158.0, 156.0, 154.0, 152.0, 150.0],
            "GBPJPY": [190.0, 188.0, 186.0, 184.0, 182.0, 180.0],
            "EURUSD": [1.10, 1.10, 1.10, 1.10, 1.10, 1.10],
            "GBPUSD": [1.27, 1.27, 1.27, 1.27, 1.27, 1.27],
        }
        res = flows.currency_strength_index(fx)
        self.assertEqual(res["ranked"][0], "JPY")
        self.assertGreater(res["scores"]["JPY"], 0)
        # Every other currency weakens against JPY on average.
        for ccy in ("USD", "EUR", "GBP"):
            self.assertLess(res["scores"][ccy], 0)
        self.assertIn("EUR", res["scores"])
        self.assertIn("GBP", res["scores"])

    def test_cross_currency_flow_has_both_legs(self):
        # Yen market drains, Aussie market gains: JPY -> AUD rotation.
        f = {"yen": [-5e6] * 10, "aussie": [8e6] * 10}
        res = flows.cross_currency_flow(
            f, currency_strength={"scores": {"JPY": -0.01, "AUD": 0.02}})
        labels = [r["label"] for r in res["rotations"]]
        self.assertIn("yen (JPY) -> aussie (AUD)", labels)
        rot = [r for r in res["rotations"]
               if r["from_market"] == "yen"][0]
        self.assertEqual(rot["from_currency"], "JPY")
        self.assertEqual(rot["to_currency"], "AUD")
        self.assertAlmostEqual(rot["from_currency_strength"], -0.01)
        self.assertAlmostEqual(rot["to_currency_strength"], 0.02)

    def test_currency_pair_flows(self):
        pf = flows.currency_pair_flows({"EURUSD": [1.0, 1.1],
                                        "USDJPY": [150.0, 150.0]})
        self.assertEqual(pf["EURUSD"]["direction"], 1)
        self.assertEqual(pf["USDJPY"]["direction"], 0)


class TestPools(unittest.TestCase):
    def _snaps(self):
        return [
            {"ts": 1, "pool": "ETH-USDC", "dex": "Uniswap",
             "chain": "Ethereum", "token0": "ETH", "token1": "USDC",
             "tvl_usd": 100.0, "volume_usd": 50.0},
            {"ts": 2, "pool": "ETH-USDC", "dex": "Uniswap",
             "chain": "Ethereum", "token0": "ETH", "token1": "USDC",
             "tvl_usd": 200.0, "volume_usd": 60.0},
            {"ts": 1, "pool": "SOL-USDC", "dex": "Raydium",
             "chain": "Solana", "token0": "SOL", "token1": "USDC",
             "tvl_usd": 500.0, "volume_usd": 90.0},
            {"ts": 2, "pool": "SOL-USDC", "dex": "Raydium",
             "chain": "Solana", "token0": "SOL", "token1": "USDC",
             "tvl_usd": 250.0, "volume_usd": 40.0},
        ]

    def test_pool_flow_ranking(self):
        res = flows.pool_flow(self._snaps())
        # Doubling pool (ETH-USDC, +100%) must rank above the shrinking one.
        self.assertEqual(res["fastest_growing"][0]["pool"], "ETH-USDC")
        self.assertAlmostEqual(res["fastest_growing"][0]["tvl_change_pct"],
                               1.0)
        self.assertEqual(res["fastest_shrinking"][0]["pool"], "SOL-USDC")
        self.assertAlmostEqual(res["total_tvl_change_usd"], -150.0)

    def test_pool_flow_signal_liquidity_up_price_flat(self):
        res = flows.pool_flow(self._snaps())
        sig = flows.pool_flow_signal(res, "ETH", threshold=0.05,
                                     price_change=0.0)
        self.assertEqual(sig["signal"], 1)
        sig2 = flows.pool_flow_signal(res, "SOL", threshold=0.05,
                                      price_change=0.0)
        self.assertEqual(sig2["signal"], -1)
        sig3 = flows.pool_flow_signal(res, "NOPE", threshold=0.05)
        self.assertEqual(sig3["signal"], 0)

    def test_chain_rollup(self):
        snaps = self._snaps() + [
            {"ts": 1, "pool": "ETH-DAI", "dex": "Curve",
             "chain": "Ethereum", "token0": "ETH", "token1": "DAI",
             "tvl_usd": 300.0, "volume_usd": 10.0},
            {"ts": 2, "pool": "ETH-DAI", "dex": "Curve",
             "chain": "Ethereum", "token0": "ETH", "token1": "DAI",
             "tvl_usd": 330.0, "volume_usd": 12.0},
            {"ts": 1, "pool": "MATIC-USDC", "dex": "QuickSwap",
             "chain": "Polygon", "token0": "MATIC", "token1": "USDC",
             "tvl_usd": 50.0, "volume_usd": 5.0},
            {"ts": 2, "pool": "MATIC-USDC", "dex": "QuickSwap",
             "chain": "Polygon", "token0": "MATIC", "token1": "USDC",
             "tvl_usd": 40.0, "volume_usd": 4.0},
        ]
        roll = flows.chain_rollup(pool_snapshots=snaps)
        by_chain = {c["chain"]: c for c in roll["chains"]}
        self.assertAlmostEqual(by_chain["Ethereum"]["tvl_usd"], 530.0)
        self.assertAlmostEqual(by_chain["Solana"]["tvl_usd"], 250.0)
        self.assertAlmostEqual(by_chain["Polygon"]["tvl_usd"], 40.0)
        self.assertEqual(roll["ranked"][0], "Ethereum")
        self.assertEqual(by_chain["Ethereum"]["n_pools"], 2)

    def test_fetch_fails_gracefully(self):
        bad_daily = flows.fetch_free_daily(
            "SPY", base_url="http://127.0.0.1:1/%s?range=%s&interval=%s")
        self.assertIn("error", bad_daily)
        bad_pools = flows.fetch_free_pool_data(
            base_url="http://127.0.0.1:1/protocols")
        self.assertIn("error", bad_pools)
        self.assertEqual(bad_pools["dexes"], [])
        bad_fx = flows.fetch_free_fx(base_url="http://127.0.0.1:1/%s")
        self.assertIn("error", bad_fx)


class TestTrackedVenues(unittest.TestCase):
    def test_venues_well_formed(self):
        self.assertGreaterEqual(len(flows.TRACKED_VENUES), 20)
        for v in flows.TRACKED_VENUES:
            self.assertIn("name", v)
            self.assertIn(v["type"], ("CEX", "DEX"))
            self.assertIn("chain", v)  # chain-or-None
            self.assertIn("data_source", v)
            self.assertTrue(v["data_source"])

    def test_cmc_discovered_venues_present(self):
        names = {v["name"] for v in flows.TRACKED_VENUES}
        for expected in ("Meteora", "Aerodrome", "Raydium", "PumpSwap",
                         "MEXC", "Bitget", "Gate", "Upbit", "Orca",
                         "Hyperliquid", "Aster", "Cetus", "LFJ", "Byreal"):
            self.assertIn(expected, names)
        chains = {v["chain"] for v in flows.TRACKED_VENUES if v["chain"]}
        for expected in ("Ethereum", "BSC", "Solana", "Base", "Sui",
                         "Avalanche"):
            self.assertIn(expected, chains)


if __name__ == "__main__":
    unittest.main(verbosity=2)
