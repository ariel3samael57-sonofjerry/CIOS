"""Tests for krakenbot/drawdown_duration.py and its paper_report wiring (job #2557)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import drawdown_duration as ddd
import paper_report


class MaxDrawdownDuration(unittest.TestCase):
    def test_longest_recovered_stretch(self):
        eq = [100, 110, 105, 108, 111, 100, 95, 99, 104, 112, 113]
        r = ddd.max_drawdown_duration(eq)
        # stretch 1: peak 1 (110) -> recovered at 4 (3 bars)
        # stretch 2: peak 4 (111) -> recovered at 9 (5 bars), trough 6 (95)
        self.assertEqual(r["bars"], 5)
        self.assertEqual((r["peak_idx"], r["trough_idx"], r["recovery_idx"]), (4, 6, 9))
        self.assertAlmostEqual(r["depth"], (111 - 95) / 111)
        self.assertFalse(r["ongoing"])
        self.assertIsNone(r["seconds"])

    def test_ongoing_drawdown_counts_to_end(self):
        eq = [100, 120, 115, 110, 112, 118]
        r = ddd.max_drawdown_duration(eq)
        self.assertEqual(r["bars"], 4)
        self.assertTrue(r["ongoing"])
        self.assertIsNone(r["recovery_idx"])
        self.assertEqual(r["trough_idx"], 3)

    def test_equal_to_peak_counts_as_recovered(self):
        r = ddd.max_drawdown_duration([100, 90, 100, 101])
        self.assertEqual(r["bars"], 2)
        self.assertFalse(r["ongoing"])

    def test_monotone_up_has_no_drawdown(self):
        r = ddd.max_drawdown_duration([1, 2, 3, 4])
        self.assertEqual(r["bars"], 0)
        self.assertIsNone(r["peak_idx"])

    def test_timestamps_give_seconds(self):
        ts = [0, 3600, 7200, 10800, 14400]
        r = ddd.max_drawdown_duration([100, 99, 98, 101, 102], ts)
        self.assertEqual(r["seconds"], 10800.0)
        self.assertEqual(ddd.format_duration(r["seconds"], r["bars"]), "3h 0m")
        self.assertEqual(ddd.format_duration(2 * 86400 + 5 * 3600, 0), "2d 5h")
        self.assertEqual(ddd.format_duration(None, 7), "7 bars")

    def test_ties_keep_earliest(self):
        r = ddd.max_drawdown_duration([100, 90, 100, 90, 100])
        self.assertEqual(r["peak_idx"], 0)

    def test_rejects_bad_values(self):
        for bad in ([100, float("nan")], [100, -1], [100, 0]):
            with self.assertRaises(ValueError):
                ddd.max_drawdown_duration(bad)
        with self.assertRaises(ValueError):
            ddd.max_drawdown_duration([1, 2], [0])

    def test_short_series(self):
        self.assertEqual(ddd.max_drawdown_duration([])["bars"], 0)
        self.assertEqual(ddd.max_drawdown_duration([5.0])["bars"], 0)


class ReportWiring(unittest.TestCase):
    def test_equity_series_sources(self):
        ts, eq = ddd.equity_series({"equity_history": [[20, 101], {"ts": 10, "equity": 100}, ["x", 1]]}, [])
        self.assertEqual((ts, eq), ([10.0, 20.0], [100.0, 101.0]))
        ts, eq = ddd.equity_series({}, [{"type": "equity", "ts": 5, "equity": 99}, {"type": "trade", "pnl": 1}])
        self.assertEqual((ts, eq), ([5.0], [99.0]))

    def test_dashboard_shows_duration(self):
        journal = [{"type": "equity", "ts": i * 3600, "equity": e}
                   for i, e in enumerate([100000, 99000, 98500, 99500, 100500, 100200])]
        m = paper_report.compute_metrics({"equity": 100200, "initial_equity": 100000}, journal)
        self.assertEqual(m["max_dd_duration"]["bars"], 4)
        md = paper_report.build_dashboard_md({"equity": 100200, "initial_equity": 100000}, journal)
        self.assertIn("Max drawdown duration: 4h 0m", md)
        self.assertIn("Paper mode only", md)

    def test_dashboard_without_history(self):
        md = paper_report.build_dashboard_md({"equity": 100000}, [])
        self.assertIn("Max drawdown duration: 0 bars", md)


if __name__ == "__main__":
    unittest.main()
