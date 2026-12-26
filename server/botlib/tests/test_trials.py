"""Tests for botlib/trials.py record_trial and strategies._spec_key.

Regression tests for the 2026-11-28 bug: record_trial stored
params=None for composite strategies (composites carry "components"
instead of "params"), and _spec_key crashed on params=None and let
different composites collide on one shared key.

Stdlib unittest only. Runnable as `python3 tests/test_trials.py`
from /root/cios/botlib.
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from botlib import strategies
from botlib import trials

COMPOSITE_A = {
    "family": "composite",
    "components": [
        {"family": "ema_cross", "params": {"fast": 12, "slow": 26},
         "weight": 1.0},
        {"family": "rsi_mean_reversion",
         "params": {"overbought": 70, "oversold": 30}, "weight": 0.8},
    ],
}
COMPOSITE_B = {
    "family": "composite",
    "components": [
        {"family": "donchian_breakout", "params": {"period": 15},
         "weight": 1.0},
        {"family": "macd_cross",
         "params": {"fast": 12, "slow": 26, "signal": 9}, "weight": 1.2},
    ],
}
VALIDATION = {"pass": False, "reasons": ["too few trades"],
              "details": {"full": {"n_trades": 5, "net": -1.0,
                                   "profit_factor": 0.5}}}


class TestRecordTrial(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False)
        self.tmp.close()
        self.path = self.tmp.name

    def tearDown(self):
        os.unlink(self.path)

    def test_composite_with_params_none_stores_empty_dict(self):
        spec = dict(COMPOSITE_A)
        spec["params"] = None
        rec = trials.record_trial(self.path, spec, VALIDATION)
        self.assertEqual(rec["params"], {})
        self.assertIsNotNone(rec["params"])
        self.assertEqual(rec["components"], COMPOSITE_A["components"])
        self.assertEqual(rec["family"], "composite")

    def test_composite_with_no_params_key_stores_empty_dict(self):
        rec = trials.record_trial(self.path, COMPOSITE_A, VALIDATION)
        self.assertEqual(rec["params"], {})

    def test_normal_strategy_params_preserved(self):
        spec = {"family": "ema_cross", "params": {"fast": 12, "slow": 26}}
        rec = trials.record_trial(self.path, spec, VALIDATION)
        self.assertEqual(rec["params"], {"fast": 12, "slow": 26})

    def test_round_trip_load_trials(self):
        trials.record_trial(self.path, COMPOSITE_A, VALIDATION)
        trials.record_trial(
            self.path, {"family": "ema_cross",
                        "params": {"fast": 12, "slow": 26}}, VALIDATION)
        loaded = trials.load_trials(self.path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["params"], {})
        self.assertEqual(loaded[0]["components"],
                         COMPOSITE_A["components"])
        self.assertEqual(loaded[1]["params"], {"fast": 12, "slow": 26})


class TestSpecKey(unittest.TestCase):
    def test_none_params_does_not_crash(self):
        spec = dict(COMPOSITE_A)
        spec["params"] = None
        key = strategies._spec_key(spec)
        self.assertEqual(key[0], "composite")

    def test_different_composites_have_different_keys(self):
        self.assertNotEqual(strategies._spec_key(COMPOSITE_A),
                            strategies._spec_key(COMPOSITE_B))

    def test_same_composite_same_key(self):
        self.assertEqual(strategies._spec_key(COMPOSITE_A),
                         strategies._spec_key(dict(COMPOSITE_A)))

    def test_composite_key_matches_tried_record_key(self):
        # The dedup path: a composite already in the trial record must
        # produce the same key as the sampler builds for it, so the
        # loop does not re-propose it.
        rec = {"family": "composite", "params": {},
               "components": COMPOSITE_A["components"]}
        self.assertEqual(strategies._spec_key(rec),
                         strategies._spec_key(COMPOSITE_A))


if __name__ == "__main__":
    unittest.main()
