#!/usr/bin/env python3
"""Unit tests for policy_guard live-trading negation and refill skip."""
from __future__ import annotations

import unittest

import policy_guard as pg


PAPER_BOILERPLATE = (
    "Paper or testnet only. No mainnet, no real wallets or keys, no secrets, "
    "no start-live. Use cios-model with fallback chain gemini, then groq."
)
KRAKEN_BOILERPLATE = (
    "PAPER ONLY — never touch PaperGuard, live order paths, keys, or wallets. "
    "No start-live, no .env/key/wallet edits, no git push or PR before "
    "2026-12-01T06:00:00-05:00. Add tests."
)


class NoLiveNegationTests(unittest.TestCase):
    def test_paper_boilerplate_no_start_live_is_allowed(self):
        for text in (
            "no start-live",
            "never start-live",
            "do not run start-live",
            "never touch live order paths",
            "Krakenbot: Study and document paper trading failure modes. " + PAPER_BOILERPLATE,
            "Krakenbot: Add paper_dashboard.json (paper only). " + KRAKEN_BOILERPLATE,
            "CIOS: Define Web4 research scope and boundaries. " + PAPER_BOILERPLATE,
            "CIOS: Document t3.micro resource limits for CI. " + PAPER_BOILERPLATE,
        ):
            with self.subTest(text=text[:60]):
                self.assertIsNone(pg.refuse_job({"title": "paper job", "spec": text}))
                self.assertFalse(any("live-trading" in v for v in pg.violations_for_text(text)))

    def test_genuine_live_trading_is_refused(self):
        cases = (
            "start-live",
            "please start-live on the bot",
            "enable live trading",
            "LIVE_TRADING = true",
            "flip the bot to live",
            "live orders on kraken",
        )
        for text in cases:
            with self.subTest(text=text):
                why = pg.refuse_job({"title": "ops", "spec": text})
                self.assertIsNotNone(why, text)
                self.assertIn("live-trading", why)

    def test_boilerplate_does_not_mask_a_real_live_request(self):
        text = PAPER_BOILERPLATE + " Also enable live trading for production."
        why = pg.refuse_job({"title": "mixed", "spec": text})
        self.assertIsNotNone(why)
        self.assertIn("live-trading", why)

    def test_do_not_enable_live_trading_is_allowed(self):
        self.assertIsNone(pg.refuse_job({
            "title": "docs",
            "spec": "Document paper mode; do not enable live trading.",
        }))


class RefillSkipTests(unittest.TestCase):
    def test_policy_refuse_exit_does_not_trigger_refill(self):
        argv = ["worker.py", "--job", "448", "--force"]
        env = {"CIOS_MESH_REFILL": "1"}
        self.assertTrue(pg.should_trigger_mesh_refill(0, argv=argv, env=env))
        self.assertFalse(pg.should_trigger_mesh_refill(pg.POLICY_REFUSE_EXIT, argv=argv, env=env))
        self.assertEqual(pg.POLICY_REFUSE_EXIT, 79)
        self.assertFalse(pg.should_trigger_mesh_refill(pg.LOAD_GUARD_SKIP_EXIT, argv=argv, env=env))
        self.assertEqual(pg.LOAD_GUARD_SKIP_EXIT, 78)
        self.assertFalse(pg.should_trigger_mesh_refill(0, argv=["worker.py"], env=env))
        self.assertFalse(pg.should_trigger_mesh_refill(0, argv=argv + ["--dry-run"], env=env))
        self.assertFalse(pg.should_trigger_mesh_refill(0, argv=argv, env={"CIOS_MESH_REFILL": "0"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
