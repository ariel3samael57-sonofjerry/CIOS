"""Unit tests for the paper-only drawdown circuit breaker (job #778)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from paper_drawdown import DrawdownCircuitBreaker, max_drawdown

H = 3600.0
DAY = 86400.0
T0 = 10 * DAY  # midnight UTC of some day


class TripTests(unittest.TestCase):
    def test_no_trip_below_threshold(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.10, max_daily_loss=0.5)
        for i, eq in enumerate([100, 105, 110, 100, 99.1]):  # 9.9% off the 110 peak
            self.assertFalse(b.update(T0 + i * H, eq))
        self.assertTrue(b.allows_entry())

    def test_trips_exactly_at_threshold(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.10, max_daily_loss=0.5)
        b.update(T0, 100)
        b.update(T0 + H, 120)
        self.assertTrue(b.update(T0 + 2 * H, 108))  # exactly 10% off 120
        self.assertFalse(b.allows_entry())
        self.assertIn("drawdown", b.reason)
        self.assertEqual(b.trips, 1)

    def test_gap_down_trips(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.10, max_daily_loss=0.5)
        b.update(T0, 100)
        self.assertTrue(b.update(T0 + H, 60))

    def test_slow_bleed_trips_across_days(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.10, max_daily_loss=0.05)
        eq = 100.0
        tripped_at = None
        for d in range(20):
            eq *= 0.99  # 1%/day: never hits the daily limit
            if b.update(T0 + d * DAY + H, eq):
                tripped_at = d
                break
        self.assertIsNotNone(tripped_at)
        self.assertIn("drawdown", b.reason)
        self.assertAlmostEqual(max_drawdown([100.0 * 0.99 ** (k + 1) for k in range(tripped_at + 1)]),
                               b.drawdown(eq), places=9)

    def test_daily_loss_trips_before_drawdown(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.20, max_daily_loss=0.05)
        b.update(T0 + H, 100)
        self.assertFalse(b.update(T0 + 2 * H, 96))
        self.assertTrue(b.update(T0 + 3 * H, 95))
        self.assertIn("daily loss", b.reason)

    def test_daily_window_resets_at_utc_midnight(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.50, max_daily_loss=0.05)
        b.update(T0 + 22 * H, 100)
        self.assertFalse(b.update(T0 + 23 * H, 97))       # -3% today
        self.assertFalse(b.update(T0 + DAY + 1 * H, 95))  # new day opens at 95
        self.assertFalse(b.update(T0 + DAY + 2 * H, 91))  # -4.2% today
        self.assertTrue(b.update(T0 + DAY + 3 * H, 90.25))  # -5% today

    def test_new_peak_raises_reference(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.10, max_daily_loss=0.5)
        b.update(T0, 100)
        self.assertFalse(b.update(T0 + H, 91))   # 9% off 100
        b.update(T0 + 2 * H, 150)
        self.assertTrue(b.update(T0 + 3 * H, 135))  # 10% off 150


class RearmTests(unittest.TestCase):
    def _tripped(self):
        b = DrawdownCircuitBreaker(max_drawdown=0.10, max_daily_loss=0.5, cooldown_s=2 * H, rearm_recovery=0.5)
        b.update(T0, 100)
        b.update(T0 + H, 89)  # trip at 89, peak 100 -> rearm target 94.5
        self.assertTrue(b.tripped)
        return b

    def test_stays_tripped_during_cooldown_even_if_recovered(self):
        b = self._tripped()
        self.assertTrue(b.update(T0 + 2 * H, 100))

    def test_stays_tripped_after_cooldown_without_recovery(self):
        b = self._tripped()
        self.assertTrue(b.update(T0 + 4 * H, 94.0))

    def test_rearms_after_cooldown_and_recovery(self):
        b = self._tripped()
        self.assertFalse(b.update(T0 + 4 * H, 94.5))
        self.assertTrue(b.allows_entry())
        self.assertEqual(b.peak, 94.5)  # fresh reference after re-arm

    def test_retrips_on_fresh_drawdown_after_rearm(self):
        b = self._tripped()
        b.update(T0 + 4 * H, 95)
        self.assertFalse(b.update(T0 + 5 * H, 86.0))  # 9.5% off 95
        self.assertTrue(b.update(T0 + 6 * H, 85.5))   # 10% off 95
        self.assertEqual(b.trips, 2)


class GuardTests(unittest.TestCase):
    def test_bad_config(self):
        for kw in ({"max_drawdown": 0}, {"max_drawdown": 1.0}, {"max_daily_loss": -0.1},
                   {"cooldown_s": -1}, {"rearm_recovery": 1.5}):
            with self.assertRaises(ValueError):
                DrawdownCircuitBreaker(**kw)

    def test_rejects_non_finite_and_out_of_order(self):
        b = DrawdownCircuitBreaker()
        b.update(T0 + H, 100)
        with self.assertRaises(ValueError):
            b.update(T0 + 2 * H, float("nan"))
        with self.assertRaises(ValueError):
            b.update(T0, 100)

    def test_breaker_never_imports_order_paths(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paper_drawdown.py")) as fh:
            src = fh.read()
        for banned in ("execution", "place_order", "LIVE_TRADING", "requests", "urllib", "os.environ"):
            self.assertNotIn(banned, src)


if __name__ == "__main__":
    unittest.main()
