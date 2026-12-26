#!/usr/bin/env python3
"""Unit tests for Ariel-only Telegram mesh controls (parse + safe mutations)."""
from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Module lives in cios_agent_skills/; this test file may sit beside it or in bin/.
for cand in (HERE / "cios_agent_skills" / "tg_control.py", HERE / "tg_control.py"):
    if cand.is_file():
        TG_PATH = cand
        break
else:
    TG_PATH = Path("/root/cios/bin/cios_agent_skills/tg_control.py")
sys.path.insert(0, str(TG_PATH.parent.parent))
import importlib.util
spec = importlib.util.spec_from_file_location("tg_control", TG_PATH)
tg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tg)


class ParseTests(unittest.TestCase):
    def test_scan_phrases(self):
        for q in (
            "scan open jobs and run them",
            "run open jobs",
            "kick workers",
            "start pending jobs",
            "Assist with pending jobs.",
            "work on pending jobs",
        ):
            rec = tg.parse_tg_control(q)
            self.assertIsNotNone(rec, q)
            self.assertEqual(rec["kind"], "tg-control", q)
            self.assertEqual(rec["op"], "scan", q)

    def test_run_one(self):
        for q in ("process job #2", "work on job #2", "run job #2", "prioritize job #453"):
            rec = tg.parse_tg_control(q)
            self.assertEqual(rec["kind"], "tg-control", q)
            self.assertEqual(rec["op"], "run", q)
            self.assertIn(rec["id"], {2, 453}, q)

    def test_run_range_but_not_list(self):
        rec = tg.parse_tg_control("Work on jobs. 1 through 100.")
        self.assertEqual(rec["op"], "run-range")
        self.assertEqual((rec["id_from"], rec["id_to"]), (1, 100))
        rec = tg.parse_tg_control("process jobs 1-100")
        self.assertEqual(rec["op"], "run-range")
        rec = tg.parse_tg_control("run jobs 1 through 100")
        self.assertEqual(rec["op"], "run-range")
        # Read-only list phrasing must be left to list-jobs.
        self.assertIsNone(tg.parse_tg_control("show jobs 1-100"))
        self.assertIsNone(tg.parse_tg_control("list jobs 1 through 100"))
        self.assertIsNone(tg.parse_tg_control("which jobs 1-25"))

    def test_cancel_retry_cap(self):
        self.assertEqual(tg.parse_tg_control("cancel job #12")["op"], "cancel")
        self.assertEqual(tg.parse_tg_control("skip job 12")["id"], 12)
        self.assertEqual(tg.parse_tg_control("retry job #9")["op"], "retry")
        cap = tg.parse_tg_control("set max workers to 5")
        self.assertEqual(cap["op"], "set-cap")
        self.assertEqual(cap["cap"], 5)

    def test_does_not_steal_worker_status(self):
        self.assertIsNone(tg.parse_tg_control("what jobs are the workers processing"))
        self.assertIsNone(tg.parse_tg_control("how many workers are running"))


class MutationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="tg-ctrl-"))
        (self.root / "queue").mkdir()
        (self.root / "state").mkdir()
        conn = sqlite3.connect(str(self.root / "queue" / "queue.db"))
        conn.executescript(
            """
            CREATE TABLE jobs (
                id INTEGER PRIMARY KEY, title TEXT, state TEXT, kind TEXT,
                paused INTEGER DEFAULT 0, priority INTEGER DEFAULT 0,
                result TEXT, updated_at REAL, spec TEXT DEFAULT '{}'
            );
            CREATE TABLE events (id INTEGER PRIMARY KEY AUTOINCREMENT, job_id INTEGER, ts REAL, msg TEXT);
            """
        )
        now = time.time()
        conn.executemany(
            "INSERT INTO jobs(id,title,state,kind,paused,priority,updated_at) VALUES(?,?,?,?,?,?,?)",
            [
                (10, "plain pending", "pending", "ops", 0, 0, now),
                (463, "junk protected", "pending", "ops", 0, 0, now),
                (11, "already done", "done", "ops", 0, 0, now),
                (12, "in flight", "running", "ops", 0, 0, now),
                (13, "[ask-Ariel] wallet job", "pending", "code", 0, 0, now),
            ],
        )
        conn.commit()
        conn.close()

    def test_non_ariel_refused(self):
        plan = tg.handle_tg_control({"op": "scan"}, is_ariel=False, cios=self.root)
        self.assertFalse(plan["success"])
        self.assertIn("Ariel-only", plan["text"])

    def test_cancel_and_protect(self):
        plan = tg.handle_tg_control({"op": "cancel", "id": 10}, is_ariel=True, cios=self.root)
        self.assertTrue(plan["success"])
        self.assertIn("Canceled job #10", plan["text"])
        conn = sqlite3.connect(str(self.root / "queue" / "queue.db"))
        st = conn.execute("SELECT state FROM jobs WHERE id=10").fetchone()[0]
        ev = conn.execute("SELECT msg FROM events WHERE job_id=10").fetchone()[0]
        conn.close()
        self.assertEqual(st, "canceled")
        self.assertIn("Telegram", ev)
        # protected
        plan = tg.handle_tg_control({"op": "cancel", "id": 463}, is_ariel=True, cios=self.root)
        self.assertFalse(plan["success"])
        self.assertIn("protected", plan["text"].lower())
        plan = tg.handle_tg_control({"op": "cancel", "id": 11}, is_ariel=True, cios=self.root)
        self.assertIn("already done", plan["text"])
        plan = tg.handle_tg_control({"op": "cancel", "id": 12}, is_ariel=True, cios=self.root)
        self.assertIn("running", plan["text"])
        plan = tg.handle_tg_control({"op": "cancel", "id": 13}, is_ariel=True, cios=self.root)
        self.assertIn("ask-Ariel", plan["text"])

    def test_set_cap_clamped(self):
        _, msg = tg.set_max_workers(5, cios=self.root)
        data = json.loads((self.root / "state" / "perf-tuning.json").read_text())
        self.assertEqual(data["max_remote_workers"], 5)
        self.assertIn("5", msg)
        cap, msg = tg.set_max_workers(99, cios=self.root)
        self.assertEqual(cap, 10)
        self.assertIn("99", msg)
        data = json.loads((self.root / "state" / "perf-tuning.json").read_text())
        self.assertEqual(data["max_remote_workers"], 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
