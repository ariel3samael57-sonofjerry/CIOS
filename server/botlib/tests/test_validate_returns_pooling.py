"""Return-pooling tests for botlib.validate (2026-12-01 gate fix).

The gate previously pooled trade results in raw price units, so one
trade on a high-priced asset dominated every pooled statistic.  These
tests pin the fix: pooled nets are sums of per-trade returns
(net / entry_price, fees included), and every threshold is unchanged.
"""

import inspect
import unittest

from botlib import validate as val


def _ohlc(closes):
    return {"open": list(closes), "high": list(closes),
            "low": list(closes), "close": list(closes),
            "pair": ["X"] * len(closes)}


def _rising(start, pct, n=200):
    out = [float(start)]
    for _ in range(n - 1):
        out.append(out[-1] * (1.0 + pct))
    return out


def _always_long(ohlc):
    return [1] * len(ohlc["close"])


_always_long.factory = "always_long"
_always_long.params = {}


class TestReturnPooling(unittest.TestCase):
    COST = {"fee_rate": 0.001}

    def test_high_price_trade_does_not_dominate(self):
        # Identical +0.1%/bar paths at wildly different price scales.
        high = {"HIGH": _ohlc(_rising(10000.0, 0.001))}
        low = {"LOW": _ohlc(_rising(1.0, 0.001))}
        both = dict(high)
        both.update(low)

        r_high = val.validate_strategy(high, _always_long, cost=self.COST)
        r_low = val.validate_strategy(low, _always_long, cost=self.COST)
        r_both = val.validate_strategy(both, _always_long, cost=self.COST)

        net_high = r_high["details"]["full"]["net"]
        net_low = r_low["details"]["full"]["net"]
        net_both = r_both["details"]["full"]["net"]

        # Equal returns -> equal pooled contribution (price pooling
        # would make net_high ~10000x net_low).
        self.assertAlmostEqual(net_high, net_low, places=9)
        self.assertAlmostEqual(net_both, net_high + net_low, places=9)
        # Sanity: the pooled net is a return sum (~0.44), not price
        # units (~2200).
        self.assertLess(net_both, 1.0)
        self.assertGreater(net_both, 0.3)

        # Same for the out-of-sample slice.
        oos_high = r_high["details"]["out_of_sample"]["out_of_sample"]["net"]
        oos_low = r_low["details"]["out_of_sample"]["out_of_sample"]["net"]
        oos_both = r_both["details"]["out_of_sample"]["out_of_sample"]["net"]
        self.assertAlmostEqual(oos_high, oos_low, places=9)
        self.assertAlmostEqual(oos_both, oos_high + oos_low, places=9)

    def test_return_totals_equal_weight(self):
        # One +1% win on a $60k asset and one -1% loss on a $0.50
        # asset: pooled PF must be 1.0, not ~120000.
        trades = [
            {"net": 600.0, "entry_price": 60000.0},
            {"net": -0.005, "entry_price": 0.50},
        ]
        tot = val._return_totals([val._trade_return(t) for t in trades])
        self.assertAlmostEqual(tot["profit_factor"], 1.0, places=9)
        self.assertAlmostEqual(tot["net"], 0.0, places=12)

    def test_thresholds_unchanged(self):
        sig = inspect.signature(val.validate_strategy)
        self.assertEqual(sig.parameters["min_trades"].default, 30)

        # IS strongly positive, OOS positive but < 0.3x IS -> the
        # OOS-efficiency floor (0.3) must still bite.
        closes = _rising(100.0, 0.002, n=140) + _rising(132.0, 0.0002, n=60)
        data = {"X": _ohlc(closes)}
        res = val.validate_strategy(data, _always_long, cost=self.COST)
        self.assertTrue(
            any("OOS efficiency" in r and "0.3" in r
                for r in res["reasons"]),
            res["reasons"])

        # Losing strategy: OOS net <= 0 and PF < 1.0 reasons intact.
        down = {"X": _ohlc(_rising(100.0, -0.001))}
        res = val.validate_strategy(down, _always_long, cost=self.COST)
        self.assertFalse(res["pass"])
        self.assertTrue(any("out-of-sample net <= 0" in r
                            for r in res["reasons"]), res["reasons"])
        self.assertTrue(any("profit factor < 1.0" in r
                            for r in res["reasons"]), res["reasons"])
        self.assertTrue(any("too few trades" in r
                            for r in res["reasons"]), res["reasons"])


if __name__ == "__main__":
    unittest.main()
