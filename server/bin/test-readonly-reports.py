#!/usr/bin/env python3
"""Unit tests for readonly_reports skills. Fixture tree only; no network
(gh is stubbed by pointing CIOS at a tree with no repo dir)."""
from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cios_agent_skills import readonly_reports as rr


def build_fixture(root: Path) -> tuple[Path, Path]:
    cios = root / "cios"
    state = cios / "state"
    (cios / "queue").mkdir(parents=True)
    (cios / "forexbot" / "state").mkdir(parents=True)
    (cios / "colab").mkdir(parents=True)
    state.mkdir(parents=True)
    conn = sqlite3.connect(str(cios / "queue" / "queue.db"))
    conn.executescript(
        """
        CREATE TABLE jobs (id INTEGER PRIMARY KEY, parent_id INTEGER, seq INTEGER,
          milestone TEXT, morder INTEGER, title TEXT, slug TEXT, size TEXT,
          min_model TEXT, kind TEXT, state TEXT, deps TEXT, spec TEXT,
          paused INTEGER, attempts INTEGER, next_try_at REAL, branch TEXT,
          pr_url TEXT, pr_number INTEGER, log_dir TEXT, result TEXT,
          created_at REAL, updated_at REAL, priority INTEGER);
        CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE ready_for_pr (id INTEGER PRIMARY KEY, source TEXT,
          job_id INTEGER, repo TEXT, worktree TEXT, branch TEXT, sha TEXT,
          title TEXT, body TEXT, base TEXT, queued_at REAL, status TEXT,
          pr_number INTEGER, pr_url TEXT, opened_at REAL, opened_day TEXT,
          note TEXT, mergeable_state TEXT, mergeable_checked_at REAL);
        """)
    now = time.time()
    rows = [
        (1, "done job", "done", "code", 0, 1, "[]", now),
        (2, "runnable job", "pending", "code", -5, 0, "[1]", now),
        (3, "dep-blocked job", "pending", "code", -5, 0, "[99]", now),
        (4, "running job", "running", "test", -1, 1, "[]", now),
        (5, "ready job", "ready-for-pr", "doc", 0, 1, "[]", now),
        (6, "retry heavy", "failed", "code", 0, 4, "[]", now),
        (7, "review job", "needs-review", "code", 0, 1, "[]", now),
    ]
    for jid, title, st, kind, mo, att, deps, upd in rows:
        conn.execute(
            "INSERT INTO jobs (id,title,state,kind,morder,attempts,deps,"
            "paused,next_try_at,created_at,updated_at,priority) "
            "VALUES (?,?,?,?,?,?,?,0,0,?,?,0)",
            (jid, title, st, kind, mo, att, deps, now, upd))
    conn.execute("INSERT INTO meta VALUES ('fail_streak','2')")
    today = rr._today_et()
    conn.execute("INSERT INTO ready_for_pr (status, opened_day) VALUES ('merged',?)", (today,))
    conn.execute("INSERT INTO ready_for_pr (status, opened_day) VALUES ('ready',NULL)")
    conn.execute("INSERT INTO ready_for_pr (status, opened_day) VALUES ('pr-opened',?)", (today,))
    conn.commit()
    conn.close()
    (cios / "queue" / "config.ini").write_text("pr_resume_max_per_day = 500\n")
    (state / "pr-pacer.json").write_text(json.dumps({
        "last_wave": {"ts": now, "note": "cap reached"},
        "headroom": [{"ts": now, "remaining": 4321}],
        "stalls": [{"ts": now, "cause": "github/quota 0"}]}))
    (cios / "forexbot" / "state" / "paper-state.json").write_text(json.dumps({
        "cash": 102065.40, "positions": {}, "trades": 13, "wins": 9,
        "realized": 2065.40, "fees": 164.03}))
    (cios / "forexbot" / "state" / "shadow-sleeve-state.json").write_text(json.dumps({
        "cash": 100000.0, "positions": {}, "trades": 0, "wins": 0,
        "realized": 0.0, "equity": 100000.0}))
    (cios / "forexbot" / "state" / "scalp-paper-state.json").write_text(json.dumps({
        "cash": 9873.04, "positions": {}, "trades": 8, "wins": 1,
        "realized": -126.96}))
    (state / "krakenbot-paper-stats.json").write_text(json.dumps({
        "cash": 97000.0, "equity": 99343.86, "realized": -643.24,
        "unrealized": -12.89, "trades": 468, "wins": 174,
        "open_positions": [{"pair": "ARBUSD", "unrealized": -6.40}]}))
    (state / "t4-auto-pack.json").write_text(json.dumps({
        "staged_batch": "b77", "job_count": 12, "account": 3,
        "email": "busybarbara36@gmail.com", "packed_et": "2026-12-05 21:37 EST"}))
    (state / "rotation-state.json").write_text(json.dumps({
        "active_account": 3, "batches": {"77": {"account": 3}}}))
    (cios / "colab" / "COLAB-ROTATION.md").write_text(
        "- Last completed: b76 (12 jobs) on account #3 (12/12 landed).\n"
        "- Also staged: b77 on account #3.\n"
        "- Next up: b78 runs on account #3.\n")
    (state / "shadow-scoreboard").mkdir()
    (state / "shadow-scoreboard" / "scorecard.md").write_text(
        "**NOT READY — Stage 1 shadow continues**\n"
        "- Days observed (organic/live evidence): 2/14\n"
        "- Blockers: observation window 2/14 days\n")
    return cios, state


class ScrubTests(unittest.TestCase):
    def test_scrubs_secrets_ips_emails(self):
        s = rr.scrub_output(
            "ip 195.88.24.195 mail a@b.com token=abc123 "
            "bot 123456789:AA" + "x" * 35 + " ghp_" + "y" * 20 +
            " hex " + "a" * 40 + " path /root/cios/state/x.json")
        for bad in ("195.88.24.195", "a@b.com", "abc123", "ghp_", "a" * 40,
                    "/root/cios"):
            self.assertNotIn(bad, s)
        self.assertIn("[redacted]", s)


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="rr-test-"))
        cls.cios, cls.state = build_fixture(cls.tmp)

    def test_queue_report(self):
        out = rr.queue_report(self.cios, self.state)
        self.assertIn("Runnable now: 1", out)
        self.assertIn("Running: 1", out)
        self.assertIn("Ready-for-PR: 1", out)
        self.assertIn("Fail streak: 2", out)
        self.assertIn("#4", out)
        self.assertIn("Retry-heavy", out)

    def test_prs_report_fallback_without_gh(self):
        out = rr.prs_report(self.cios, self.state)
        self.assertIn("Open PRs: 1", out)
        self.assertIn("Merged total: 1", out)
        self.assertIn("Opens today: 2 / 500 cap", out)
        self.assertIn("cap reached", out)

    def test_books_report(self):
        out = rr.books_report(self.cios, self.state)
        self.assertIn("Forex main: equity $102,065.40", out)
        self.assertIn("expectancy $+158.88/trade", out)
        self.assertIn("Kraken:", out)
        self.assertIn("ARBUSD", out)
        self.assertIn("paper-only", out)

    def test_batches_report_no_email(self):
        out = rr.batches_report(self.cios, self.state)
        self.assertIn("b76", out)
        self.assertIn("b77", out)
        self.assertIn("account #3", out)
        self.assertNotIn("@gmail.com", out)

    def test_brief_report_sections(self):
        out = rr.brief_report(self.cios, self.state)
        for head in ("Done:", "Running:", "Blocked:", "Needs you:"):
            self.assertIn(head, out)
        self.assertIn("NOT READY", out)
        self.assertIn("2/14", out)
        self.assertIn("Paper books", out)

    def test_missing_db_degrades(self):
        empty = Path(tempfile.mkdtemp())
        out = rr.queue_report(empty, empty)
        self.assertIn("not readable", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
