#!/usr/bin/env python3
"""Unit tests for cios-mesh-coord scan-and-run, stale reap, and refill flock."""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent


def _load_coord(cios: Path):
    src = Path(os.environ.get("CIOS_MESH_COORD", str(HERE.parent / "bin" / "cios-mesh-coord")))
    if not src.is_file():
        # Live Ubuntu layout: /root/cios/bin/cios-mesh-coord, tests in /root/cios/queue/
        alt = cios / "bin" / "cios-mesh-coord"
        src = alt if alt.is_file() else Path("/root/cios/bin/cios-mesh-coord")
    if not src.is_file():
        raise FileNotFoundError("cios-mesh-coord not found at %s" % src)
    loader = importlib.machinery.SourceFileLoader("cios_mesh_coord_under_test", str(src))
    spec = importlib.util.spec_from_loader("cios_mesh_coord_under_test", loader)
    mod = importlib.util.module_from_spec(spec)
    # Point the module at the temp CIOS before exec? Paths are set at import.
    os.environ["CIOS"] = str(cios)
    os.environ["HOME"] = str(cios)
    sys.modules.pop("cios_mesh_coord_under_test", None)
    # Re-exec after env is set so CIOS/Q/STATE bind to the temp tree.
    spec.loader.exec_module(mod)
    # Force-rebind paths in case the module was cached from a previous test.
    mod.CIOS = cios
    mod.HOME = cios
    mod.Q = cios / "queue"
    mod.OUT = cios / "out" / "cios-queue"
    mod.STATE = cios / "state"
    mod.LOCKS = mod.STATE / "locks"
    mod.USAGE = mod.STATE / "model-usage.json"
    mod.CFG_PATH = mod.Q / "config.ini"
    mod.LOG = mod.OUT / "mesh.log"
    mod.DISPATCH_LOCK = mod.Q / "mesh-dispatch.lock"
    return mod


def _make_tree() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mesh-coord-"))
    (root / "queue").mkdir()
    (root / "state" / "locks").mkdir(parents=True)
    (root / "out" / "cios-queue").mkdir(parents=True)
    (root / "bin").mkdir()
    (root / "state" / "perf-tuning.json").write_text(json.dumps({
        "max_remote_workers": 7,
        "backend_chain": ["groq", "openrouter"],
        "history": [],
    }))
    (root / "queue" / "config.ini").write_text("[model]\ngemini_daily_cap=180\n")
    conn = sqlite3.connect(str(root / "queue" / "queue.db"))
    conn.executescript(
        """
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY,
            parent_id INTEGER,
            seq INTEGER DEFAULT 0,
            milestone TEXT,
            morder INTEGER DEFAULT 0,
            title TEXT,
            slug TEXT,
            size TEXT,
            min_model TEXT,
            kind TEXT,
            state TEXT DEFAULT 'pending',
            deps TEXT DEFAULT '[]',
            spec TEXT DEFAULT '{}',
            paused INTEGER DEFAULT 0,
            attempts INTEGER DEFAULT 0,
            next_try_at REAL DEFAULT 0,
            branch TEXT,
            pr_url TEXT,
            pr_number INTEGER,
            log_dir TEXT,
            result TEXT,
            created_at REAL,
            updated_at REAL,
            priority INTEGER DEFAULT 0
        );
        CREATE TABLE events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER,
            ts REAL,
            msg TEXT
        );
        """
    )
    now = time.time()
    rows = [
        (1, "pending work A", "pending", 10, 0, "ops"),
        (2, "pending work B", "pending", 50, 0, "ops"),
        (3, "already done", "done", 0, 0, "ops"),
        (4, "ready for pr", "ready-for-pr", 0, 0, "ops"),
        (5, "failed job", "failed", 0, 0, "ops"),
        (6, "stale running", "running", 0, now - 600, "ops"),
        (7, "fresh running", "running", 0, now - 5, "ops"),
        (8, "live running", "running", 0, now - 600, "ops"),
        (9, "paused pending", "pending", 0, 0, "ops"),
        (10, "ask hold", "pending", 0, 0, "ops"),
        (11, "kbot", "pending", 0, 0, "kbot-selfdev"),
        (12, "blocked job", "blocked-needs-bigger-model", 0, 0, "ops"),
        (13, "low pri pending", "pending", 1, 0, "ops"),
        (14, "split parent", "split", 0, 0, "ops"),
        (15, "child of split", "pending", 0, 0, "ops"),
    ]
    for jid, title, state, pri, updated, kind in rows:
        upd = updated if updated else now
        paused = 1 if jid == 9 else 0
        title_x = title if jid != 10 else "[ask-Ariel] dangerous wallet"
        conn.execute(
            "INSERT INTO jobs(id,title,state,priority,updated_at,created_at,kind,size,min_model,paused,deps,spec,morder)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (jid, title_x, state, pri, upd, now, kind, "S", "mid", paused, "[]", "{}", jid),
        )
    conn.execute("UPDATE jobs SET deps=? WHERE id=15", ("[14]",))
    conn.commit()
    conn.close()
    return root


class FakeCQ:
    def __init__(self, db_path: Path):
        self.db_path = db_path

    def db(self):
        c = sqlite3.connect(str(self.db_path))
        c.row_factory = sqlite3.Row
        return c

    def event(self, c, jid, msg):
        c.execute("INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)", (jid, time.time(), msg))

    def is_ask_ariel(self, row) -> bool:
        title = row["title"] or ""
        return "[ask-Ariel]" in title and "wallet" in title.lower()

    def deps_done(self, c, row, skip_stuck=False):
        # Intentionally strict: split parents are not satisfied here, so
        # ready_jobs must use deps_allow_run (which treats 'split' as done).
        try:
            deps = json.loads(row["deps"] or "[]")
        except Exception:
            deps = []
        if not deps:
            return True
        for d in deps:
            r = self.get(c, d)
            if r is None:
                return False
            if r["state"] in ("done", "ready-for-pr"):
                continue
            if skip_stuck and r["state"] in ("failed", "needs-review", "blocked-needs-bigger-model"):
                continue
            return False
        return True

    def get(self, c, jid):
        return c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()


class MeshCoordTests(unittest.TestCase):
    def setUp(self):
        self.root = _make_tree()
        self.mod = _load_coord(self.root)
        self.cq = FakeCQ(self.root / "queue" / "queue.db")
        sys.modules["cq"] = self.cq
        self.mod.policy_guard = None
        self.started: list[int] = []

        def fake_start(jid, chain):
            self.started.append(int(jid))
            return mock.Mock()

        self.mod.start_worker = fake_start
        self.mod.load1 = lambda: 0.2
        self.mod.mem_avail_mb = lambda: 5000.0
        self.mod.writer_busy = lambda: False
        self.mod.n_workers = lambda: len(self.started)
        self.mod.inflight_jobs = lambda: {8}  # live running job
        self.mod.worker_start_times = lambda: []  # no live workers unless a test says so
        self.mod.remaining = lambda: {"groq": 10, "openrouter": 5}
        self.mod.weighted_order = lambda rem: [b for b, n in rem.items() if n > 0]
        # Avoid EC2 refuse path
        self._home_ec2 = Path("/home/ec2-user")

    def tearDown(self):
        sys.modules.pop("cq", None)

    def test_reap_stale_running_without_pid(self):
        c = self.cq.db()
        n = self.mod.requeue_stale_running(c, min_age_sec=60.0)
        # 6 is stale with no pid; 7 is fresh (under grace); 8 is inflight
        states = {r["id"]: r["state"] for r in c.execute("SELECT id,state FROM jobs WHERE id IN (6,7,8)")}
        c.close()
        self.assertGreaterEqual(n, 1)
        self.assertEqual(states[6], "pending")
        self.assertEqual(states[7], "running")
        self.assertEqual(states[8], "running")

    def test_reap_skips_job_with_predating_live_worker(self):
        # Cycle workers claim jobs without --job in argv, so inflight_jobs
        # misses them. A live worker that predates the claim may own the
        # job and it must not be reaped (2026-12-02 #901, reaped at 81s).
        self.mod.inflight_jobs = lambda: set()
        self.mod.worker_start_times = lambda: [time.time() - 700]
        c = self.cq.db()
        n = self.mod.requeue_stale_running(c, min_age_sec=60.0)
        states = {r["id"]: r["state"] for r in c.execute("SELECT id,state FROM jobs WHERE id IN (6,7,8)")}
        c.close()
        self.assertEqual(n, 0)
        self.assertEqual(states[6], "running")

    def test_ready_jobs_treats_split_parent_as_done(self):
        c = self.cq.db()
        jobs = self.mod.ready_jobs(c, set())
        ids = [int(j["id"]) for j in jobs]
        c.close()
        self.assertIn(15, ids)
        self.assertNotIn(14, ids)

    def test_scan_fills_by_priority_and_respects_cap(self):
        # cap 2, zero running. perf-tuning overlays MAX_REMOTE inside scan_and_run.
        (self.root / "state" / "perf-tuning.json").write_text('{"max_remote_workers": 2}')
        self.mod.STATE = self.root / "state"
        self.mod.MAX_REMOTE = 2
        self.mod.n_workers = lambda: 0
        # 2500 MB is enough for a remote slot (2048) but not spare-cpu local (3072).
        self.mod.mem_avail_mb = lambda: 2500.0
        rec = self.mod.scan_and_run()
        self.assertTrue(rec["ok"])
        # Highest priority pending first: #2 (50) then #1 (10), not paused/ask/kbot
        self.assertEqual(rec["started"], [2, 1])
        self.assertEqual(self.started, [2, 1])

    def test_scan_throttles_on_load(self):
        # C2 2026-12-26: remote ceiling is 10.0 (measured baseline median
        # 5.67/p90 9.54); baseline load 6.5 must NOT throttle remotes.
        self.mod.load1 = lambda: 10.5
        rec = self.mod.scan_and_run()
        self.assertEqual(rec["skipped"], "load")
        self.assertEqual(self.started, [])

    def test_scan_dispatches_at_baseline_load(self):
        self.mod.load1 = lambda: 6.5
        self.mod.n_workers = lambda: 0
        rec = self.mod.scan_and_run()
        self.assertNotEqual(rec["skipped"], "load")
        self.assertTrue(self.started)

    def test_scan_throttles_on_mem(self):
        self.mod.mem_avail_mb = lambda: 100.0
        self.mod.n_workers = lambda: 0
        rec = self.mod.scan_and_run()
        self.assertIn(rec["skipped"], {"mem", "no-start"})
        self.assertEqual(self.started, [])

    def test_scan_reports_full_when_cap_reached(self):
        (self.root / "state" / "perf-tuning.json").write_text('{"max_remote_workers": 7}')
        self.mod.STATE = self.root / "state"
        self.mod.MAX_REMOTE = 7
        self.mod.n_workers = lambda: 7
        # Below MEM_MIN_LOCAL_MB so spare-cpu ml2 does not start extra slots.
        self.mod.mem_avail_mb = lambda: 2500.0
        rec = self.mod.scan_and_run()
        self.assertEqual(rec["skipped"], "full")
        self.assertEqual(self.started, [])

    def test_target_job_bumps_priority_and_dispatches(self):
        self.mod.n_workers = lambda: 0
        rec = self.mod.scan_and_run(target_ids={13}, bump=True)
        self.assertIn(13, rec["started"])
        self.assertIn(13, rec["prioritized"])
        c = self.cq.db()
        pri = c.execute("SELECT priority FROM jobs WHERE id=13").fetchone()[0]
        c.close()
        self.assertGreaterEqual(pri, 80)

    def test_retry_failed_then_dispatch(self):
        self.mod.n_workers = lambda: 0
        rec = self.mod.scan_and_run(target_ids={5}, retry=True, bump=True)
        self.assertIn(5, rec["retried"])
        self.assertIn(5, rec["started"])

    def test_done_job_is_not_started(self):
        self.mod.n_workers = lambda: 0
        rec = self.mod.scan_and_run(target_ids={3, 4}, bump=True)
        self.assertEqual(rec["started"], [])
        self.assertEqual(rec["skipped"], "no-jobs")

    def test_dispatch_lock_prevents_double_start(self):
        fd = self.mod.acquire_dispatch_lock(nonblocking=True)
        self.assertIsNotNone(fd)
        try:
            # A refill-style acquire must fail while the first holder is active.
            fd2 = self.mod.acquire_dispatch_lock(nonblocking=True)
            self.assertIsNone(fd2)
        finally:
            self.mod.release_dispatch_lock(fd)
        fd3 = self.mod.acquire_dispatch_lock(nonblocking=True)
        self.assertIsNotNone(fd3)
        self.mod.release_dispatch_lock(fd3)

    def test_main_refill_exits_cleanly_when_locked(self):
        # Hold the lock in a child process — fcntl.flock is per-process, so a
        # second acquire in this test process would succeed and look like a miss.
        import subprocess as sp
        holder = self.root / "hold_lock.py"
        holder.write_text(
            "import fcntl, os, sys, time\n"
            "path = sys.argv[1]\n"
            "fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o644)\n"
            "fcntl.flock(fd, fcntl.LOCK_EX)\n"
            "sys.stdout.write('locked\\n')\n"
            "sys.stdout.flush()\n"
            "time.sleep(8)\n"
        )
        proc = sp.Popen(
            [sys.executable, str(holder), str(self.mod.DISPATCH_LOCK)],
            stdout=sp.PIPE,
        )
        try:
            line = proc.stdout.readline()
            self.assertIn(b"locked", line)
            import io
            buf = io.StringIO()
            with mock.patch("sys.stdout", buf):
                rc = self.mod.main(["--scan-and-run", "--refill", "--json"])
            self.assertEqual(rc, 0)
            raw = buf.getvalue()
            rec = None
            for line in reversed(raw.splitlines()):
                if line.startswith("{") and line.endswith("}"):
                    rec = json.loads(line)
                    break
            self.assertIsNotNone(rec, raw)
            self.assertEqual(rec["skipped"], "locked")
            self.assertEqual(self.started, [])
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()

    def test_apply_perf_tuning_accepts_up_to_10(self):
        (self.root / "state" / "perf-tuning.json").write_text(json.dumps({
            "max_remote_workers": 10,
        }))
        self.mod.STATE = self.root / "state"
        self.mod.apply_perf_tuning()
        self.assertEqual(self.mod.MAX_REMOTE, 10)
        (self.root / "state" / "perf-tuning.json").write_text(json.dumps({
            "max_remote_workers": 99,
        }))
        self.mod.apply_perf_tuning()
        self.assertEqual(self.mod.MAX_REMOTE, self.mod.HARD_MAX_REMOTE)

    def test_trigger_refill_is_nonblocking_spawn(self):
        with mock.patch.object(self.mod.subprocess, "Popen") as popen:
            popen.return_value = mock.Mock()
            ok = self.mod.trigger_mesh_refill()
            self.assertTrue(ok)
            popen.assert_called_once()
            argv = popen.call_args[0][0]
            self.assertIn("--refill", argv)
            self.assertIn("--scan-and-run", argv)
            self.assertTrue(popen.call_args[1].get("start_new_session"))


    def test_should_refill_backlog_respects_floor_and_cooldown(self):
        now = 1_000_000.0
        ok, why = self.mod.should_refill_backlog(20, None, now, min_pending=20, cooldown=3600)
        self.assertFalse(ok)
        self.assertEqual(why, "ok")
        ok, why = self.mod.should_refill_backlog(19, None, now, min_pending=20, cooldown=3600)
        self.assertTrue(ok)
        self.assertEqual(why, "low")
        ok, why = self.mod.should_refill_backlog(5, now - 100, now, min_pending=20, cooldown=3600)
        self.assertFalse(ok)
        self.assertEqual(why, "cooldown")
        ok, why = self.mod.should_refill_backlog(5, now - 3601, now, min_pending=20, cooldown=3600)
        self.assertTrue(ok)
        self.assertEqual(why, "low")

    def test_maybe_refill_backlog_spawns_once_then_cools_down(self):
        self.mod.MIN_PENDING_BACKLOG = 20
        self.mod.BACKLOG_COOLDOWN_SEC = 3600
        self.mod.STATE = self.root / "state"
        self.mod.LOCKS = self.root / "state" / "locks"
        self.mod.OUT = self.root / "out" / "cios-queue"
        self.mod.CIOS = self.root
        expand = self.root / "bin" / "cios-queue-expand"
        expand.write_text("#!/usr/bin/env python3\nprint('expand')\n")
        expand.chmod(0o755)
        with mock.patch.object(self.mod.subprocess, "Popen") as popen:
            popen.return_value = mock.Mock()
            rec = self.mod.maybe_refill_backlog(pending=5, now=1_000_000.0)
            self.assertTrue(rec["triggered"])
            popen.assert_called_once()
            argv = popen.call_args[0][0]
            self.assertIn("--max-add", argv)
            self.assertTrue((self.root / "state" / "backlog-refill.json").is_file())
            # Second call inside the cooldown must not spawn again.
            rec2 = self.mod.maybe_refill_backlog(pending=5, now=1_000_000.0 + 10)
            self.assertFalse(rec2["triggered"])
            self.assertEqual(rec2["skipped"], "cooldown")
            self.assertEqual(popen.call_count, 1)
        # Above the floor: never spawn.
        with mock.patch.object(self.mod.subprocess, "Popen") as popen:
            rec3 = self.mod.maybe_refill_backlog(pending=20, now=1_000_000.0 + 10_000)
            self.assertFalse(rec3["triggered"])
            self.assertEqual(rec3["skipped"], "ok")
            popen.assert_not_called()

    def test_apply_perf_tuning_reads_min_pending_backlog(self):
        (self.root / "state" / "perf-tuning.json").write_text(json.dumps({
            "max_remote_workers": 7,
            "min_pending_backlog": 15,
        }))
        self.mod.STATE = self.root / "state"
        self.mod.apply_perf_tuning()
        self.assertEqual(self.mod.MIN_PENDING_BACKLOG, 15)


    def test_spare_cpu_skips_policy_refused_jobs(self):
        import policy_guard
        self.mod.policy_guard = policy_guard
        self.mod.n_workers = lambda: 0
        self.mod.inflight_jobs = lambda: set()
        self.started.clear()
        c = self.cq.db()
        now = time.time()
        c.execute(
            "INSERT INTO jobs(id,title,state,priority,updated_at,created_at,kind,size,min_model,paused,deps,spec,morder)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (20, "paper only docs", "pending", 90, now, now, "ops", "S", "mid", 0, "[]",
             "Paper or testnet only. No secrets, no start-live.", 20),
        )
        c.execute(
            "INSERT INTO jobs(id,title,state,priority,updated_at,created_at,kind,size,min_model,paused,deps,spec,morder)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (21, "enable live trading now", "pending", 99, now, now, "ops", "S", "mid", 0, "[]",
             "enable live trading and start-live on kraken", 21),
        )
        c.commit()
        rec = {"started": [], "skipped": "", "reason": ""}
        self.mod._fill_spare_local(c, rec)
        c.close()
        self.assertIn(20, rec["started"])
        self.assertNotIn(21, rec["started"])
        self.assertNotIn(21, self.started)
        self.assertIn(20, self.started)

    def test_log_does_not_double_write_when_stdout_is_log(self):
        log = self.mod.LOG
        log.write_text("")
        with log.open("a") as fh:
            old = sys.stdout
            try:
                sys.stdout = fh
                self.mod.log("once-only line")
            finally:
                sys.stdout = old
        body = log.read_text()
        self.assertEqual(body.count("once-only line"), 1)


class WorkerRefillTests(unittest.TestCase):
    def test_worker_refill_only_on_job_flag(self):
        # Import trigger from the staged or live worker.py without running main.
        src = Path(os.environ.get("CIOS_WORKER_PY", str(HERE / "worker.py")))
        if not src.is_file():
            src = Path("/root/cios/queue/worker.py")
        text = src.read_text()
        self.assertIn("def trigger_mesh_refill", text)
        self.assertIn("--scan-and-run", text)
        self.assertIn("--refill", text)
        # Refill is gated by should_trigger_mesh_refill (policy-refuse skips it).
        self.assertIn("should_trigger_mesh_refill", text)

    def test_policy_refuse_exit_does_not_trigger_refill(self):
        sys.path.insert(0, str(HERE))
        import policy_guard as pg
        argv = ["worker.py", "--job", "1"]
        self.assertTrue(pg.should_trigger_mesh_refill(0, argv=argv, env={}))
        self.assertFalse(pg.should_trigger_mesh_refill(pg.POLICY_REFUSE_EXIT, argv=argv, env={}))
        self.assertFalse(pg.should_trigger_mesh_refill(pg.LOAD_GUARD_SKIP_EXIT, argv=argv, env={}))
        # Wrapper also skips the hook via should_trigger_mesh_refill.
        candidates = [
            Path(os.environ.get("CIOS_JOB_WORKER", "")),
            HERE.parent / "bin" / "cios-job-worker",
            Path("/root/cios/bin/cios-job-worker"),
        ]
        src = next((c for c in candidates if c and c.is_file()), None)
        self.assertIsNotNone(src, "cios-job-worker not found")
        text = src.read_text()
        self.assertIn("should_trigger_mesh_refill", text)
        self.assertIn("if should_trigger_mesh_refill(rc, argv=sys.argv):", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
