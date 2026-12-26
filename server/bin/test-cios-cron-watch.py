#!/usr/bin/env python3
"""Unit tests for cios_cron_watch (no server side effects when run with tmp dirs)."""
import os
import sys
import time
import tempfile
import unittest
from pathlib import Path
from unittest import mock

# Isolate all paths before import.
TMP = Path(tempfile.mkdtemp(prefix="cron-watch-test-"))
os.environ["CIOS"] = str(TMP / "cios")
os.environ["STATE"] = str(TMP / "cios" / "state")
os.environ["OUT"] = str(TMP / "cios" / "out")
os.environ["LOCKDIR"] = str(TMP / "cios" / "state" / "locks")
os.environ["ADMIN_LOG"] = str(TMP / "cios" / "out" / "admin" / "admin.log")
os.environ["TZ"] = "America/New_York"
if hasattr(time, "tzset"):
    time.tzset()

# Import from the directory under test (same dir as this file, or CIOS/bin).
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cios_cron_watch as cw  # noqa: E402

# Point module-level paths at the temp tree (import already happened with env).
cw.CIOS = Path(os.environ["CIOS"])
cw.STATE = Path(os.environ["STATE"])
cw.OUT = Path(os.environ["OUT"])
cw.HBDIR = cw.STATE / "cron-heartbeat"
cw.LOCKDIR = Path(os.environ["LOCKDIR"])
cw.REPORTS = cw.OUT / "reports"
cw.ADMIN_LOG = Path(os.environ["ADMIN_LOG"])
cw.CRON_WATCH_LOG = cw.OUT / "admin" / "cron-watch.log"
cw.STATUS_PATH = cw.HBDIR / "STATUS.md"
cw.REPORT_SNIPPET = cw.REPORTS / "cron-heartbeat.md"
cw.WRAP = cw.CIOS / "bin" / "cron-wrap"
cw.PID_FILES = [cw.OUT / "test-all-run.pid"]


def touch(path: Path, when: float):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x")
    os.utime(path, (when, when))


def write_hb(name: str, status: str, ended: int, exitc: int = 0):
    cw.HBDIR.mkdir(parents=True, exist_ok=True)
    (cw.HBDIR / name).write_text(
        "name=%s\nstatus=%s\nexit=%s\nstarted=%s\nended=%s\nwhen=test\npid=1\n" %
        (name, status, exitc, ended - 5, ended)
    )


def job(name) -> dict:
    for j in cw.JOBS:
        if j["name"] == name:
            return j
    raise KeyError(name)


class CronWatchTests(unittest.TestCase):
    def setUp(self):
        # Rebuild isolated dirs each test; jobs keep original Path objects from
        # import-time OUT/STATE, so tests must either patch job paths or use
        # the evaluate helpers with a copied job.
        self.now = 1_700_000_000.0  # fixed

    def ev(self, name, last=None, hb=None, now=None, **overrides):
        now = now or self.now
        j = dict(job(name))
        j.update(overrides)
        # Use a private path so tests do not depend on the real server tree.
        p = TMP / "logs" / name
        if last is not None:
            touch(p, last)
            j["paths"] = [p]
        else:
            j["paths"] = [p]  # missing
        if hb is not None:
            write_hb(name, hb.get("status", "ok"), int(hb.get("ended", now)), hb.get("exit", 0))
        else:
            hb_path = cw.HBDIR / name
            if hb_path.exists():
                hb_path.unlink()
        return cw.evaluate_job(j, now)

    def test_evolve_daily_not_stale_after_16h(self):
        # The bug: watchdog expected 6h, alerting after the 02:15-only change.
        rec = self.ev("evolve", last=self.now - 16 * 3600)
        self.assertFalse(rec["stale"], rec)
        self.assertFalse(rec["overdue_2x"], rec)
        self.assertEqual(rec["expected_every_s"], 24 * 3600)

    def test_evolve_stale_after_26h(self):
        rec = self.ev("evolve", last=self.now - 26 * 3600)
        self.assertTrue(rec["stale"], rec)

    def test_evolve_overdue_2x_after_49h(self):
        rec = self.ev("evolve", last=self.now - 49 * 3600)
        self.assertTrue(rec["stale"], rec)
        self.assertTrue(rec["overdue_2x"], rec)
        # Heavy job: never auto-started.
        self.assertFalse(cw.should_catchup(job("evolve"), rec))

    def test_dev_cycle_stale_and_catchup_after_2x(self):
        rec = self.ev("dev-cycle", last=self.now - 45 * 60, runner="cron")
        self.assertTrue(rec["stale"], rec)
        self.assertTrue(rec["overdue_2x"], rec)
        j = dict(job("dev-cycle"))
        j["runner"] = "cron"
        self.assertTrue(cw.should_catchup(j, rec))

    def test_systemd_job_never_caught_up(self):
        rec = self.ev("dev-cycle", last=self.now - 45 * 60)
        self.assertTrue(rec["stale"], rec)
        self.assertTrue(rec["overdue_2x"], rec)
        self.assertEqual(rec["runner"], "systemd")
        self.assertFalse(cw.should_catchup(job("dev-cycle"), rec))

    def test_scheduler_state_counts_as_last_run(self):
        state = cw.STATE / "scheduler" / "state.json"
        state.parent.mkdir(parents=True, exist_ok=True)
        finished = int(self.now - 120)
        from datetime import datetime, timezone
        iso = datetime.fromtimestamp(finished, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        state.write_text('{"jobs": {"dev-cycle": {"last_outcome": "OK", "last_finished_at": "%s"}}}' % iso)
        rec = self.ev("dev-cycle", last=self.now - 3 * 3600)
        self.assertFalse(rec["stale"], rec)
        self.assertTrue(rec["path"].startswith("scheduler:"), rec)
        state.unlink()

    def test_dev_cycle_fresh(self):
        rec = self.ev("dev-cycle", last=self.now - 5 * 60)
        self.assertFalse(rec["stale"], rec)
        self.assertFalse(cw.should_catchup(job("dev-cycle"), rec))

    def test_self_dev_pending_not_stale(self):
        rec = self.ev("self-dev", last=None)
        self.assertTrue(rec["pending"], rec)
        self.assertFalse(rec["stale"], rec)
        self.assertFalse(cw.should_catchup(job("self-dev"), rec))

    def test_muse_job_never_caught_up(self):
        rec = self.ev("collab-sync", last=self.now - 3 * 3600)
        self.assertTrue(rec["stale"], rec)
        self.assertTrue(rec["overdue_2x"], rec)
        self.assertFalse(cw.should_catchup(job("collab-sync"), rec))

    def test_heartbeat_wins_over_older_log(self):
        rec = self.ev("dev-cycle", last=self.now - 3 * 3600, hb={"status": "ok", "ended": int(self.now - 60)})
        self.assertFalse(rec["stale"], rec)
        self.assertIsNotNone(rec["heartbeat"])
        self.assertEqual(rec["heartbeat"]["status"], "ok")
        self.assertTrue(rec["path"].startswith("heartbeat:"))

    def test_watchdog_not_caught_up(self):
        rec = self.ev("health-watchdog", last=self.now - 2 * 3600)
        self.assertTrue(rec["stale"], rec)
        self.assertFalse(cw.should_catchup(job("health-watchdog"), rec))

    def test_stale_pidfile_removed(self):
        pidf = cw.OUT / "test-all-run.pid"
        pidf.parent.mkdir(parents=True, exist_ok=True)
        pidf.write_text("99999999\n")
        actions = cw.clean_stale_locks(now=self.now)
        kinds = [a["kind"] for a in actions]
        self.assertIn("removed_stale_pidfile", kinds)
        self.assertFalse(pidf.exists())

    def test_status_written(self):
        recs = {"evolve": self.ev("evolve", last=self.now - 3600)}
        cw.write_status(recs, [], [], self.now)
        self.assertTrue(cw.STATUS_PATH.is_file())
        self.assertTrue(cw.REPORT_SNIPPET.is_file())
        text = cw.STATUS_PATH.read_text()
        self.assertIn("evolve", text)
        self.assertIn("Stale: none", text)

    def test_parse_heartbeat(self):
        write_hb("evolve", "timeout", 12345, 124)
        hb = cw.parse_heartbeat(cw.HBDIR / "evolve")
        self.assertEqual(hb["status"], "timeout")
        self.assertEqual(hb["exit"], 124)
        self.assertEqual(hb["ended"], 12345)

    def test_held_lock_with_old_mtime_but_recent_run_is_not_overdue(self):
        # flock(1) leaves lock mtime at creation; a co-scheduled run must not
        # be flagged just because the lock file looks old.
        lock = TMP / "locks" / "collab.lock"
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.write_text("")
        os.utime(lock, (self.now - 11 * 3600, self.now - 11 * 3600))
        logp = TMP / "logs" / "collab-sync"
        touch(logp, self.now - 30)
        last_by_job = {"collab-sync": self.now - 30}
        with mock.patch.object(cw, "lock_held", return_value=True):
            actions = cw.clean_stale_locks(now=self.now, last_by_job=last_by_job)
        kinds = [a["kind"] for a in actions if a.get("job") == "collab-sync"]
        self.assertNotIn("lock_held_overdue", kinds, actions)

    def test_held_lock_with_stale_job_is_overdue(self):
        last_by_job = {"collab-sync": self.now - 3 * 3600}
        with mock.patch.object(cw, "lock_held", return_value=True):
            # Ensure the lock file exists so the checker looks at it.
            for job in cw.JOBS:
                if job["name"] == "collab-sync":
                    lp = TMP / "locks" / "collab2.lock"
                    lp.parent.mkdir(parents=True, exist_ok=True)
                    lp.write_text("")
                    job["locks"] = [lp]
                    break
            actions = cw.clean_stale_locks(now=self.now, last_by_job=last_by_job)
        kinds = [a["kind"] for a in actions if a.get("job") == "collab-sync"]
        self.assertIn("lock_held_overdue", kinds, actions)

    def test_catalog_has_expected_owners(self):
        names = {j["name"]: j["owner"] for j in cw.JOBS}
        self.assertEqual(names["evolve"], "grok")
        self.assertEqual(names["collab-sync"], "muse")
        self.assertEqual(names["ai-evolution"], "muse")
        self.assertEqual(names["dev-cycle"], "grok")
        # 02:15 daily, not 6h
        self.assertEqual(job("evolve")["every"], 24 * 3600)
        self.assertEqual(job("dev-cycle")["every"], 20 * 60)


if __name__ == "__main__":
    unittest.main()
