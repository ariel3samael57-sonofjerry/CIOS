"""Unit tests for botlib.valuation — stdlib unittest only.

Run:  python3 tests/test_valuation.py   (from the botlib directory)
  or:  python3 -m unittest discover -s tests -v   (from /root/cios)

Every numeric expectation below was worked out BY HAND, not copied
from the implementation. No network access: live-fetch functions are
not exercised here (they are exercised by the run log instead).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from botlib import valuation as val


def approx(a, b, tol=1e-6):
    return a is not None and b is not None and abs(a - b) <= tol


class TestProductionCost(unittest.TestCase):
    def test_hand_computed_example(self):
        # Synthetic network, worked out by hand:
        #   hashrate 1,000,000 H/s x 0.001 J/H = 1,000 W
        #   daily energy = 1,000 W x 86,400 s / 3.6e6 J/kWh = 24 kWh/day
        #   daily cost at $0.05/kWh = 24 x 0.05 = $1.20/day
        #   blocks/day = 86,400 / 600 = 144; reward 2 coins
        #   coins/day = 144 x 2 = 288
        #   cost/coin = 1.20 / 288 = $0.0041666667
        cost = val.production_cost(1_000_000, 0.001, 600, 2.0, 0.05)
        self.assertTrue(approx(cost, 1.20 / 288, tol=1e-9), cost)

    def test_hand_computed_second_price(self):
        # Same network at $0.10/kWh: daily cost $2.40 -> $0.0083333333/coin.
        cost = val.production_cost(1_000_000, 0.001, 600, 2.0, 0.10)
        self.assertTrue(approx(cost, 2.40 / 288, tol=1e-9), cost)

    def test_cost_scales_linearly_with_elec_price(self):
        base = val.production_cost(5e15, 0.21e-6, 150, 6.25, 0.05)
        doubled = val.production_cost(5e15, 0.21e-6, 150, 6.25, 0.10)
        self.assertTrue(approx(doubled, 2 * base, tol=1e-9))

    def test_btc_sanity_against_hand_computation(self):
        # BTC, hand-computed: 1.01219e21 H/s x 17.5e-12 J/H = 1.7713325e10 W
        #   daily kWh = 1.7713325e10 x 86,400 / 3.6e6 = 425,119,800 kWh
        #   daily cost at $0.05 = $21,255,990; coins/day = 144 x 3.125 = 450
        #   cost/coin = 21,255,990 / 450 = $47,235.53
        cost = val.production_cost(1.01219e21, 17.5e-12, 600, 3.125, 0.05)
        self.assertTrue(approx(cost, 47235.53, tol=0.5), cost)

    def test_invalid_inputs_raise(self):
        for kwargs in (
            dict(hashrate=0, efficiency_j_per_hash=0.001, block_time_s=600,
                 block_reward=2.0, elec_price=0.05),
            dict(hashrate=1e6, efficiency_j_per_hash=-1, block_time_s=600,
                 block_reward=2.0, elec_price=0.05),
            dict(hashrate=1e6, efficiency_j_per_hash=0.001, block_time_s=0,
                 block_reward=2.0, elec_price=0.05),
            dict(hashrate=1e6, efficiency_j_per_hash=0.001, block_time_s=600,
                 block_reward=0, elec_price=0.05),
            dict(hashrate=1e6, efficiency_j_per_hash=0.001, block_time_s=600,
                 block_reward=2.0, elec_price=0),
        ):
            with self.assertRaises(ValueError, msg=str(kwargs)):
                val.production_cost(**kwargs)


class TestHalving(unittest.TestCase):
    def test_halving_doubles_cost(self):
        # Halving halves the block reward, so coins/day halves and the
        # cost per coin doubles exactly (same hashrate, same power).
        before = val.production_cost(1e18, 17.5e-12, 600, 3.125, 0.05)
        after = val.production_cost(1e18, 17.5e-12, 600, 1.5625, 0.05)
        self.assertTrue(approx(after, 2 * before, tol=1e-9),
                        (before, after))

    def test_halving_profiles(self):
        btc = val.coin_profile("BTC")
        self.assertEqual(btc["block_reward"], 3.125)
        self.assertEqual(btc["next_halving"]["reward_after"], 1.5625)
        ltc = val.coin_profile("LTC")
        self.assertEqual(ltc["block_reward"], 6.25)
        self.assertEqual(ltc["next_halving"]["reward_after"], 3.125)
        # DOGE and XMR have no halving at all.
        self.assertIsNone(val.coin_profile("DOGE")["next_halving"])
        self.assertIsNone(val.coin_profile("XMR")["next_halving"])


class TestHashrateFromDifficulty(unittest.TestCase):
    def test_sha256_roundtrip(self):
        # difficulty 1, 600 s block: 2**32 / 600 = 7,158,278.83 H/s.
        hr = val.hashrate_from_difficulty(1, 600)
        self.assertTrue(approx(hr, 2 ** 32 / 600, tol=1e-3), hr)

    def test_equihash_factor(self):
        # Zcash: difficulty x 2**13 / block_time.
        hr = val.hashrate_from_difficulty(115299404.17, 25, 2 ** 13)
        self.assertTrue(approx(hr, 115299404.17 * 8192 / 25, tol=1.0), hr)

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            val.hashrate_from_difficulty(0, 600)
        with self.assertRaises(ValueError):
            val.hashrate_from_difficulty(100, 0)


class TestSignal(unittest.TestCase):
    def test_price_below_cost_is_buy_bias(self):
        self.assertEqual(val.valuation_signal(90, 100), 1)
        self.assertEqual(val.valuation_signal(100, 100), 1)  # at cost

    def test_price_far_above_cost_is_caution(self):
        self.assertEqual(val.valuation_signal(300, 100), -1)
        self.assertEqual(val.valuation_signal(250, 100), -1)  # at 2.5x

    def test_price_moderately_above_cost_is_neutral(self):
        self.assertEqual(val.valuation_signal(150, 100), 0)
        self.assertEqual(val.valuation_signal(249, 100), 0)

    def test_missing_cost_is_neutral_not_invented(self):
        self.assertEqual(val.valuation_signal(100, None), 0)
        self.assertEqual(val.valuation_signal(100, 0), 0)
        self.assertEqual(val.valuation_signal(None, 100), 0)

    def test_custom_thresholds(self):
        self.assertEqual(
            val.valuation_signal(110, 100, buy_below=1.2, caution_above=3.0), 1)
        self.assertEqual(
            val.valuation_signal(200, 100, buy_below=1.2, caution_above=3.0), 0)


class TestStrategyInterface(unittest.TestCase):
    def test_generate_signals_shape_and_direction(self):
        # Fixed cost $100: closes below cost -> +1, far above -> -1.
        fn = val.valuation_strategy("BTC", cost=100.0)
        ohlc = {"close": [90, 95, 150, 300, 80]}
        self.assertEqual(fn(ohlc), [1, 1, 0, -1, 1])
        self.assertEqual(fn.factory, "valuation_btc")
        self.assertEqual(fn.params["symbol"], "BTC")

    def test_cost_series_overrides_fixed_cost(self):
        fn = val.valuation_strategy("BTC", cost=100.0)
        ohlc = {"close": [150, 150]}
        # Same close, different per-bar cost: first bar cost 200 -> +1,
        # second bar cost 50 -> -1 (150 >= 2.5 x 50).
        self.assertEqual(fn(ohlc, cost_series=[200.0, 50.0]), [1, -1])

    def test_pos_coin_strategy_refused(self):
        with self.assertRaises(ValueError):
            val.valuation_strategy("ETH")

    def test_register_helper(self):
        registry = {}
        added = val.register_valuation_strategies(registry)
        self.assertIn("valuation", registry)
        self.assertIn("valuation_btc", registry)
        self.assertIn("valuation_ltc", registry)
        self.assertEqual(sorted(added), sorted(registry))
        fn = registry["valuation_btc"](cost=100.0)
        self.assertEqual(fn({"close": [50]}), [1])


class TestProfilesAndFairValue(unittest.TestCase):
    def test_pos_coin_returns_not_applicable(self):
        fv = val.fair_value("ETH")
        self.assertFalse(fv["applicable"])
        self.assertIn("proof-of-stake", fv["reason"].lower())
        profile = val.coin_profile("ETH")
        self.assertFalse(profile["mineable"])
        self.assertFalse(profile["applicable"])

    def test_unknown_symbol_raises_for_profile(self):
        with self.assertRaises(ValueError):
            val.coin_profile("NOPE")

    def test_fair_value_with_injected_stats_and_price(self):
        # BTC with injected stats/price (no network): cost at $0.05 must
        # match the hand-computed $47,235.53 from TestProductionCost.
        stats = {"hashrate": 1.01219e21, "source": "test", "stale": False}
        fv = val.fair_value("BTC", stats=stats, price=59388.50)
        self.assertTrue(fv["applicable"])
        self.assertTrue(approx(fv["cost_by_scenario"][0.05], 47235.53, tol=0.5))
        self.assertTrue(approx(fv["reference_ratio"],
                               59388.50 / fv["reference_cost"], tol=1e-9))
        # Ratio ~1.26 at $0.05 -> neutral (between 1.0 and 2.5).
        self.assertEqual(fv["signal"], 0)

    def test_fair_value_below_cost_signals_buy(self):
        stats = {"hashrate": 1.01219e21, "source": "test", "stale": False}
        fv = val.fair_value("BTC", stats=stats, price=40000.0)
        self.assertEqual(fv["signal"], 1)

    def test_fair_value_far_above_cost_signals_caution(self):
        stats = {"hashrate": 1.01219e21, "source": "test", "stale": False}
        fv = val.fair_value("BTC", stats=stats, price=150000.0)
        self.assertEqual(fv["signal"], -1)

    def test_merged_mining_allocation(self):
        # LTC+DOGE share one hashrate; revenue-share allocation must give
        # BOTH coins the same price/cost ratio (the combined ratio), and
        # the allocated costs must reproduce the combined daily cost.
        merged = val.merged_mining_value(
            ltc_stats={"hashrate": 2.4447e15, "source": "test"},
            doge_stats={"hashrate": 2.4447e15, "source": "test"},
            ltc_price=43.90, doge_price=0.0567317)
        self.assertTrue(merged["applicable"])
        by_scn = merged["cost_by_scenario"][0.05]
        # Allocated costs x coins/day must sum to the combined daily cost.
        total = (by_scn["LTC"] * merged["ltc_coins_per_day"]
                 + by_scn["DOGE"] * merged["doge_coins_per_day"])
        self.assertTrue(approx(total,
                               by_scn["combined_daily_energy_cost_usd"],
                               tol=1e-3), total)
        ratio = merged["ratio_by_scenario"][0.05]
        self.assertTrue(approx(ratio["LTC"], ratio["DOGE"], tol=1e-9))
        self.assertTrue(approx(ratio["LTC"], ratio["combined"], tol=1e-9))
        # Revenue shares sum to 1.
        self.assertTrue(approx(merged["ltc_revenue_share"]
                               + merged["doge_revenue_share"], 1.0, tol=1e-9))

    def test_etc_profile_flags_stale_gap(self):
        etc = val.coin_profile("ETC")
        self.assertFalse(etc["in_kraken_universe"])
        self.assertIn("GAP", etc["hashrate_source"])
        self.assertIsNotNone(etc.get("stale_hashrate"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
