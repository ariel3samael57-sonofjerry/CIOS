#!/usr/bin/env python3
"""Tests for cios-scheduler (stdlib-only, run: python3 test-cios-scheduler.py).

Most tests run against a temporary CIOS_ROOT so they never touch live state.
Two tests validate the REAL schedule.ini and its generated OnCalendar
expressions (read-only). Run on the EC2 box where systemd-analyze exists.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEDULER_FILE = HERE / "cios-scheduler"
REAL_CONFIG = HERE.parent / "scheduler" / "schedule.ini"


def load_module():
    # cios-scheduler has no .py suffix, so the loader must be explicit.
    import importlib.machinery
    loader = importlib.machinery.SourceFileLoader("cios_scheduler", str(SCHEDULER_FILE))
    spec = importlib.util.spec_from_loader("cios_scheduler", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


sched = load_module()


class TmpRoot(unittest.TestCase):
    """Base class: point CIOS_ROOT at a temp dir for the whole test."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cios-sched-test-"))
        self.old_env = {k: os.environ.get(k) for k in
                        ("CIOS_ROOT", "CIOS_UNITS_DIR", "CIOS_LOAD_GUARD")}
        os.environ["CIOS_ROOT"] = str(self.tmp)
        os.environ["CIOS_UNITS_DIR"] = str(self.tmp / "units")
        (self.tmp / "bin").mkdir()
        (self.tmp / "scheduler").mkdir()
        (self.tmp / "out").mkdir()
        self.write_guard(ok=True)

    def tearDown(self):
        for key, value in self.old_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_guard(self, ok=True):
        guard = self.tmp / "bin" / "cios-load-guard"
        if ok:
            guard.write_text("#!/bin/sh\necho 'ok: test guard passes'\nexit 0\n")
        else:
            guard.write_text("#!/bin/sh\necho 'skip: test block (cpu 99%)'\nexit 1\n")
        guard.chmod(0o755)

    def write_stub(self, name, body):
        path = self.tmp / "bin" / name
        path.write_text(body)
        path.chmod(0o755)
        return path

    def write_config(self, text):
        (self.tmp / "scheduler" / "schedule.ini").write_text(text)
        return sched.load_config()

    def basic_config(self, **overrides):
        opts = {
            "schedule": "*/20 * * * *",
            "command": str(self.tmp / "bin" / "stub-ok"),
            "owner": "muse",
            "mutex": "none",
            "timeout": "15m",
            "load_gate": "yes",
            "retries": "0",
            "log": str(self.tmp / "out" / "testjob.log"),
        }
        opts.update(overrides)
        lines = ["[testjob]"] + [f"{k} = {v}" for k, v in opts.items()]
        return self.write_config("\n".join(lines) + "\n")


class TestDurations(unittest.TestCase):
    def test_parse_duration(self):
        self.assertEqual(sched.parse_duration("55m"), 3300)
        self.assertEqual(sched.parse_duration("90m"), 5400)
        self.assertEqual(sched.parse_duration("1h"), 3600)
        self.assertEqual(sched.parse_duration("300s"), 300)
        self.assertEqual(sched.parse_duration("14d"), 14 * 86400)
        self.assertEqual(sched.parse_duration(" 5m "), 300)

    def test_parse_duration_bad(self):
        for bad in ("", "55", "5x", "m", "-5m", "1.5h"):
            with self.assertRaises(ValueError, msg=bad):
                sched.parse_duration(bad)

    def test_fmt_duration(self):
        self.assertEqual(sched.fmt_duration(45), "45s")
        self.assertEqual(sched.fmt_duration(125), "2m05s")
        self.assertEqual(sched.fmt_duration(3723), "1h02m")
        self.assertEqual(sched.fmt_duration(None), "-")

    def test_parse_next_elapse(self):
        dt = sched._parse_next_elapse("Tue 2026-12-01 14:00:00 UTC")
        self.assertEqual((dt.year, dt.month, dt.day, dt.hour), (2026, 12, 1, 14))
        self.assertIsNotNone(dt.tzinfo)
        dt2 = sched._parse_next_elapse("1796133600000000")  # 2026-12-01 14:00 UTC
        self.assertEqual((dt2.year, dt2.month, dt2.day, dt2.hour), (2026, 12, 1, 14))
        self.assertIsNone(sched._parse_next_elapse(""))
        self.assertIsNone(sched._parse_next_elapse("n/a"))
        self.assertIsNone(sched._parse_next_elapse("garbage"))


class TestCron(unittest.TestCase):
    def test_parse_fields(self):
        cron = sched.parse_cron("*/20 * * * *")
        self.assertEqual(cron["minute"], {0, 20, 40})
        self.assertIsNone(cron["hour"])
        cron = sched.parse_cron("15 0,6,12,18 * * *")
        self.assertEqual(cron["hour"], {0, 6, 12, 18})
        cron = sched.parse_cron("0 4 * * 0")
        self.assertEqual(cron["dow"], {0})
        cron = sched.parse_cron("0 4 * * sun")
        self.assertEqual(cron["dow"], {0})
        cron = sched.parse_cron("0 4 * * 7")
        self.assertEqual(cron["dow"], {0})
        cron = sched.parse_cron("0 9 1 jan *")
        self.assertEqual(cron["month"], {1})

    def test_parse_bad(self):
        for bad in ("* * * *", "*/20 * * * * *", "61 * * * *", "0 24 * * *",
                    "0 0 32 * *", "0 0 * 13 *", "0 0 * * 8", "*/0 * * * *"):
            with self.assertRaises(ValueError, msg=bad):
                sched.parse_cron(bad)

    def test_oncalendar(self):
        cases = {
            "*/20 * * * *": "*-*-* *:00,20,40:00",
            "*/15 * * * *": "*-*-* *:00,15,30,45:00",
            "*/30 * * * *": "*-*-* *:00,30:00",
            "15 0,6,12,18 * * *": "*-*-* 00,06,12,18:15:00",
            "5 0,6,12,18 * * *": "*-*-* 00,06,12,18:05:00",
            "0 4 * * 0": "Sun *-*-* 04:00:00",
            "0 9 1 * *": "*-*-01 09:00:00",
            "50 */3 * * *": "*-*-* 00,03,06,09,12,15,18,21:50:00",
            "40 */6 * * *": "*-*-* 00,06,12,18:40:00",
            "25 4 * * *": "*-*-* 04:25:00",
        }
        for cron, expected in cases.items():
            self.assertEqual(sched.cron_to_oncalendar(cron), expected, cron)

    def test_oncalendar_parses_under_systemd(self):
        analyzer = shutil.which("systemd-analyze")
        if not analyzer:
            self.skipTest("systemd-analyze not available")
        exprs = ["*/20 * * * *", "15 0,6,12,18 * * *", "0 4 * * 0",
                 "0 9 1 * *", "50 */3 * * *", "5 1 * * *"]
        for cron in exprs:
            oncal = sched.cron_to_oncalendar(cron) + " America/New_York"
            proc = subprocess.run([analyzer, "calendar", oncal],
                                  capture_output=True, text=True, timeout=30)
            self.assertEqual(proc.returncode, 0, f"{oncal}: {proc.stderr}")


class TestValidate(TmpRoot):
    def test_good_config(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg = self.basic_config()
        self.assertEqual(sched.validate_config(cfg), [])

    def test_bad_schedule(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg = self.basic_config(schedule="not a cron")
        self.assertTrue(any("bad schedule" in e for e in sched.validate_config(cfg)))

    def test_missing_command(self):
        cfg = self.basic_config(command="/nonexistent/nope")
        self.assertTrue(any("not found" in e for e in sched.validate_config(cfg)))

    def test_bad_mutex(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg = self.basic_config(mutex="bogus")
        self.assertTrue(any("bad mutex" in e for e in sched.validate_config(cfg)))

    def test_bad_timeout(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg = self.basic_config(timeout="5s")
        self.assertTrue(any("timeout" in e for e in sched.validate_config(cfg)))
        cfg = self.basic_config(timeout="13h")
        self.assertTrue(any("timeout" in e for e in sched.validate_config(cfg)))

    def test_bad_ionice(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg = self.basic_config(ionice="9:9")
        self.assertTrue(any("ionice" in e for e in sched.validate_config(cfg)))

    def test_bad_owner(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg = self.basic_config(owner="someone-else")
        self.assertTrue(any("bad owner" in e for e in sched.validate_config(cfg)))

    def test_missing_owner(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg = self.basic_config()
        cfg.remove_option("testjob", "owner")
        self.assertTrue(any("missing 'owner'" in e for e in sched.validate_config(cfg)))


class TestGenerate(TmpRoot):
    def test_generate_units(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        cfg_text = (
            "[alpha]\n"
            f"schedule = 15 0,6,12,18 * * *\ncommand = {self.tmp}/bin/stub-ok\n"
            "owner = muse\nmutex = kraken\ntimeout = 90m\nmemory_max = 600M\n"
            "[watchdog]\nschedule = */15 * * * *\n"
            f"command = {self.tmp}/bin/stub-ok\nowner = shared\nmutex = none\ntimeout = 15m\n"
            "managed = no\n"
        )
        self.write_config(cfg_text)
        rc = sched.cmd_generate(argparse_namespace())
        self.assertEqual(rc, 0)
        units = Path(os.environ["CIOS_UNITS_DIR"])
        self.assertTrue((units / "cios-alpha.service").exists())
        self.assertTrue((units / "cios-alpha.timer").exists())
        self.assertFalse((units / "cios-watchdog.service").exists())
        self.assertFalse((units / "cios-watchdog.timer").exists())
        service = (units / "cios-alpha.service").read_text()
        self.assertIn("TimeoutStartSec=5700s", service)  # 90m + 5m margin
        self.assertIn("MemoryMax=600M", service)
        self.assertIn("ExecStart=", service)
        self.assertIn("cios-scheduler run alpha", service)
        timer = (units / "cios-alpha.timer").read_text()
        self.assertIn("OnCalendar=*-*-* 00,06,12,18:15:00 America/New_York", timer)
        self.assertIn("Persistent=true", timer)
        # Repo copies exist too.
        repo_units = self.tmp / "bin" / "scheduler" / "units"
        self.assertTrue((repo_units / "cios-alpha.service").exists())
        self.assertTrue((repo_units / "cios-alpha.timer").exists())
        self.assertTrue((self.tmp / "bin" / "scheduler" / "schedule.ini").exists())

    def test_generate_refuses_invalid(self):
        self.write_config("[bad]\nschedule = nope\ncommand = /bin/true\n"
                          "mutex = none\ntimeout = 15m\n")
        rc = sched.cmd_generate(argparse_namespace())
        self.assertEqual(rc, 2)


def argparse_namespace():
    import argparse
    return argparse.Namespace()


class TestStateAndMutex(TmpRoot):
    def test_run_record_roundtrip(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        self.basic_config()
        record = {"job": "testjob", "stamp": sched.utc_stamp(), "outcome": "OK",
                  "started_at": sched.iso_utc(), "finished_at": sched.iso_utc(),
                  "duration_s": 1.5, "exit_code": 0, "pid": os.getpid(),
                  "reason": "", "attempt": 0, "output_tail": ""}
        sched.write_run_record("testjob", record)
        sched.update_state_for_run("testjob", record)
        back = sched.read_run_records("testjob")
        self.assertEqual(len(back), 1)
        self.assertEqual(back[0]["outcome"], "OK")
        state = sched.load_state()
        self.assertEqual(state["jobs"]["testjob"]["last_outcome"], "OK")

    def test_mutex_contention(self):
        with sched.GroupMutex("kraken"):
            with self.assertRaises(OSError):
                with sched.GroupMutex("kraken"):
                    pass
        # After release, it can be taken again.
        with sched.GroupMutex("kraken"):
            pass

    def test_lost_detection(self):
        # Fake a RUNNING record with a dead pid.
        dead_pid = 999999
        try:
            os.kill(dead_pid, 0)
            self.skipTest("pid 999999 unexpectedly alive")
        except ProcessLookupError:
            pass
        state = {"jobs": {"testjob": {"status": "running", "pid": dead_pid,
                                     "started_at": "2026-11-23T00:00:00Z", "attempt": 0}}}
        sched.save_state(state)
        result = sched.mark_lost_if_stale("testjob")
        self.assertEqual(result["outcome"], "LOST")
        self.assertEqual(sched.load_state()["jobs"]["testjob"]["status"], "lost")

    def test_still_running_detection(self):
        state = {"jobs": {"testjob": {"status": "running", "pid": os.getpid(),
                                     "started_at": sched.iso_utc(), "attempt": 0}}}
        sched.save_state(state)
        result = sched.mark_lost_if_stale("testjob")
        self.assertEqual(result["outcome"], "STILL_RUNNING")

    def test_prune_run_records(self):
        job_dir = sched.runs_dir() / "testjob"
        job_dir.mkdir(parents=True)
        old = {"job": "testjob", "stamp": "20260101T000000Z", "outcome": "OK",
               "started_at": "2026-01-01T00:00:00Z"}
        (job_dir / "20260101T000000Z-ok.json").write_text(json.dumps(old))
        self.assertEqual(sched.prune_run_records("testjob"), 1)
        self.assertEqual(list(job_dir.glob("*.json")), [])

    def test_prune_old_run_dirs(self):
        base = self.tmp / "lang-sync"
        base.mkdir()
        old = base / "2026-10-01T000000-ET"
        new = base / "2026-11-23T000000-ET"
        other = base / "current.meta"
        old.mkdir()
        new.mkdir()
        other.mkdir()
        ancient = time.time() - 60 * 86400
        os.utime(old, (ancient, ancient))
        removed = sched.prune_old_run_dirs(str(base), 14 * 86400)
        self.assertEqual(removed, ["2026-10-01T000000-ET"])
        self.assertTrue(new.exists())
        self.assertTrue(other.exists())


class TestRun(TmpRoot):
    def run_job(self, job="testjob", attempt=0):
        import argparse
        return sched.cmd_run(argparse.Namespace(job=job, attempt=attempt, retry=False))

    def test_run_ok(self):
        self.write_stub("stub-ok", "#!/bin/sh\necho hello-from-stub\nexit 0\n")
        self.basic_config()
        self.assertEqual(self.run_job(), 0)
        state = sched.load_state()
        self.assertEqual(state["jobs"]["testjob"]["last_outcome"], "OK")
        log = (self.tmp / "out" / "testjob.log").read_text()
        self.assertIn("hello-from-stub", log)
        records = sched.read_run_records("testjob")
        self.assertEqual(records[0]["outcome"], "OK")
        self.assertEqual(records[0]["exit_code"], 0)

    def test_run_failure_no_retry(self):
        self.write_stub("stub-ok", "#!/bin/sh\necho boom\nexit 3\n")
        self.basic_config(retries="0")
        self.assertEqual(self.run_job(), 1)
        state = sched.load_state()
        self.assertEqual(state["jobs"]["testjob"]["last_outcome"], "FAILED")
        self.assertEqual(state["jobs"]["testjob"]["last_exit_code"], 3)
        self.assertEqual(state["jobs"]["testjob"]["consecutive_failures"], 1)

    def test_run_timeout(self):
        self.write_stub("stub-ok", "#!/bin/sh\nsleep 12\nexit 0\n")
        self.basic_config(timeout="10s")
        started = time.time()
        self.assertEqual(self.run_job(), 1)
        self.assertLess(time.time() - started, 30)
        state = sched.load_state()
        self.assertEqual(state["jobs"]["testjob"]["last_outcome"], "TIMEOUT")

    def test_run_load_gate_blocks(self):
        self.write_guard(ok=False)
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        self.basic_config(retries="0")
        self.assertEqual(self.run_job(), 0)  # deferral is not a failure
        state = sched.load_state()
        self.assertEqual(state["jobs"]["testjob"]["last_outcome"], "MISSED")
        self.assertIn("skip:", state["jobs"]["testjob"]["last_reason"])

    def test_run_load_gate_defer_with_retry(self):
        self.write_guard(ok=False)
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        self.basic_config(retries="1")
        self.assertEqual(self.run_job(), 0)
        state = sched.load_state()
        self.assertEqual(state["jobs"]["testjob"]["last_outcome"], "DEFERRED")

    def test_schedule_retry_sets_accuracy(self):
        import subprocess
        from unittest import mock
        ok = subprocess.CompletedProcess([], 0, "", "")
        with mock.patch.object(subprocess, "run", return_value=ok) as m:
            self.assertTrue(sched.schedule_retry("testjob", 1, 300, "load"))
        cmd = m.call_args[0][0]
        self.assertIn("--timer-property=AccuracySec=5s", cmd)
        self.assertIn("--on-active=300s", cmd)

    def test_run_ok_cancels_pending_retry(self):
        import subprocess
        from unittest import mock
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        self.basic_config()
        ok = subprocess.CompletedProcess([], 0, "ok: test\n", "")
        with mock.patch.object(subprocess, "run", return_value=ok) as m:
            self.assertEqual(self.run_job(), 0)
        stops = [c for c in m.call_args_list
                 if "cios-testjob-retry.timer" in c[0][0]]
        self.assertEqual(len(stops), 1)
        self.assertEqual(stops[0][0][0][:3], ["systemctl", "--user", "stop"])

    def test_run_unknown_job(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        self.basic_config()
        self.assertEqual(self.run_job(job="nope"), 2)

    def test_run_still_running_defers(self):
        self.write_stub("stub-ok", "#!/bin/sh\nexit 0\n")
        self.basic_config()
        state = {"jobs": {"testjob": {"status": "running", "pid": os.getpid(),
                                     "started_at": sched.iso_utc(), "attempt": 0}}}
        sched.save_state(state)
        self.assertEqual(self.run_job(), 0)
        self.assertEqual(sched.load_state()["jobs"]["testjob"]["last_outcome"], "DEFERRED")


class TestRealConfig(unittest.TestCase):
    """Read-only checks against the real schedule.ini being deployed."""

    def test_real_config_valid(self):
        if not REAL_CONFIG.exists():
            self.skipTest(f"real config not present yet: {REAL_CONFIG}")
        cfg = sched.load_config(REAL_CONFIG)
        errors = sched.validate_config(cfg)
        self.assertEqual(errors, [])
        self.assertEqual(len(sched.job_names(cfg)), 21)

    def test_real_oncalendars_parse(self):
        if not REAL_CONFIG.exists():
            self.skipTest(f"real config not present yet: {REAL_CONFIG}")
        analyzer = shutil.which("systemd-analyze")
        if not analyzer:
            self.skipTest("systemd-analyze not available")
        cfg = sched.load_config(REAL_CONFIG)
        for job in sched.job_names(cfg):
            oncal = sched.cron_to_oncalendar(sched.job_setting(cfg, job, "schedule"))
            oncal += " America/New_York"
            proc = subprocess.run([analyzer, "calendar", oncal],
                                  capture_output=True, text=True, timeout=30)
            self.assertEqual(proc.returncode, 0, f"{job}: {oncal}: {proc.stderr}")

    def test_real_ownership_split(self):
        """The Muse/Grok split from ~/cios/collab/STATE.md, locked in."""
        if not REAL_CONFIG.exists():
            self.skipTest(f"real config not present yet: {REAL_CONFIG}")
        cfg = sched.load_config(REAL_CONFIG)
        by_owner: dict[str, set] = {}
        for job in sched.job_names(cfg):
            by_owner.setdefault(sched.job_setting(cfg, job, "owner"), set()).add(job)
        self.assertEqual(by_owner.get("grok"), {
            "dev-cycle", "evolve", "self-improve", "queue-planner",
            "nightly-sync", "report-drive", "self-dev", "self-dev-watch",
            "intel-web", "intel-macro",
            "queue-scores", "daily-summary", "postmortem", "research"})
        self.assertEqual(by_owner.get("muse"), {
            "lang-sync", "journal-rotate", "backup-prune", "security-update",
            "cost-check", "collab-sync"})
        self.assertEqual(by_owner.get("tbd"), None)
        self.assertEqual(by_owner.get("shared"), {"watchdog"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
