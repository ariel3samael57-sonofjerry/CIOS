#!/usr/bin/env python3
"""sqlite3.Row has no .get() on Python 3.14; queue helpers must hide that."""
from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cq
import routing


def _row(milestone="M0", pr_url=None, kind="doc", title="t", size="S"):
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.execute(
        "CREATE TABLE jobs(id INTEGER, kind TEXT, size TEXT, title TEXT, "
        "milestone TEXT, pr_url TEXT, attempts INTEGER)"
    )
    c.execute(
        "INSERT INTO jobs VALUES(1, ?, ?, ?, ?, ?, 0)",
        (kind, size, title, milestone, pr_url),
    )
    return c.execute("SELECT * FROM jobs").fetchone()


class RowCompatTests(unittest.TestCase):
    def test_sqlite_row_has_no_get_and_contains_is_false(self):
        row = _row()
        self.assertFalse(hasattr(row, "get"))
        with self.assertRaises(AttributeError):
            row.get("milestone")
        # This is the pitfall: membership tests column names as False.
        self.assertFalse("milestone" in row)
        self.assertIn("milestone", row.keys())

    def test_as_dict_and_row_get(self):
        row = _row(milestone="KRAKEN", pr_url=None)
        d = cq.as_dict(row)
        self.assertIsInstance(d, dict)
        self.assertEqual(d["milestone"], "KRAKEN")
        self.assertIsNone(d["pr_url"])
        self.assertEqual(cq.row_get(row, "milestone"), "KRAKEN")
        self.assertIsNone(cq.row_get(row, "pr_url"))
        self.assertEqual(cq.row_get(row, "missing", "DEF"), "DEF")
        self.assertEqual(cq.row_get(d, "milestone"), "KRAKEN")
        self.assertEqual(cq.row_get(d, "missing", "DEF"), "DEF")
        self.assertIsNone(cq.as_dict(None))
        self.assertEqual(cq.row_get(None, "x", 1), 1)
        # already a dict is returned as-is
        self.assertIs(cq.as_dict(d), d)

    def test_cq_get_returns_dict_with_get(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as td:
            dbp = Path(td) / "queue.db"
            old = cq.DB
            try:
                cq.DB = dbp
                c = cq.db()
                jid = cq.add_job(c, "Row compat test", size="S", kind="doc")
                c.commit()
                job = cq.get(c, jid)
                self.assertIsInstance(job, dict)
                self.assertEqual(job.get("title"), "Row compat test")
                self.assertEqual(job.get("missing", "x"), "x")
                self.assertEqual(cq.children(c, jid), [])
                self.assertIsNone(cq.get(c, 999999))
            finally:
                cq.DB = old

    def test_clear_fail_streak_lifts_backoff(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            dbp = Path(td) / "queue.db"
            old = cq.DB
            try:
                cq.DB = dbp
                c = cq.db()
                cq.meta_set(c, "fail_streak", 3)
                cq.meta_set(c, "next_cycle_at", "9999999999")
                c.commit()
                cq.clear_fail_streak(c)
                c.commit()
                self.assertEqual(cq.meta_get(c, "fail_streak"), "0")
                self.assertEqual(cq.meta_get(c, "next_cycle_at"), "0")
            finally:
                cq.DB = old

    def test_record_job_outcome_accepts_sqlite_row(self):
        row = _row(milestone="KRAKEN", pr_url="https://example.invalid/pr/1",
                   kind="test", title="Add tests")
        logged = []

        def fake_log(payload):
            logged.append(payload)

        with mock.patch.object(routing, "scheduler", create=True):
            import scheduler as sched
            with mock.patch.object(sched, "log_outcome", side_effect=fake_log):
                routing.record_job_outcome(row, "done", 3, "local", "squash-merged abc", is_kraken=True)
        self.assertEqual(len(logged), 1)
        self.assertGreaterEqual(logged[0]["value"], 2.0)
        self.assertTrue(logged[0]["success"])
        self.assertEqual(logged[0]["id"], 1)


if __name__ == "__main__":
    unittest.main()
