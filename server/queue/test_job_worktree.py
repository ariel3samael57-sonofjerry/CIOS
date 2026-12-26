#!/usr/bin/env python3
"""Regression tests for per-job workdir setup/cleanup locking.

Covers the overnight failures:
  RuntimeError git -C work/job-N rc=128 (workdir removed mid-run)
  IsADirectoryError on work/job-N (treating a dir as a file)
  Parallel workers must not delete each other's work/job-N dirs.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

# Import the module under test from the same directory, even if cwd differs.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import job_worktree as jw  # noqa: E402


def _init_repo(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.name", "test"], check=True)
    (path / "README").write_text("ref\n")
    subprocess.run(["git", "-C", str(path), "add", "README"], check=True)
    subprocess.run(["git", "-C", str(path), "commit", "-q", "-m", "init"], check=True)


def _git_ok(path: Path) -> bool:
    r = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--is-inside-work-tree"],
        text=True, capture_output=True,
    )
    return r.returncode == 0 and "true" in (r.stdout or "").lower()


class JobWorktreeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="jw-test-"))
        self.work = self.tmp / "work"
        self.ref = self.work / "CIOS"
        _init_repo(self.ref)
        self._orig = {
            "WORK_ROOT": jw.WORK_ROOT,
            "REFERENCE": jw.REFERENCE,
            "DISK_MAX_PCT": jw.DISK_MAX_PCT,
            "DISK_MIN_FREE_GB": jw.DISK_MIN_FREE_GB,
            "WORK_MAX_MB": jw.WORK_MAX_MB,
            "CLONE_HEADROOM_MB": jw.CLONE_HEADROOM_MB,
            "STALE_UNLOCKED_SEC": jw.STALE_UNLOCKED_SEC,
            "CIOS": jw.CIOS,
            "Q": jw.Q,
        }
        jw.WORK_ROOT = self.work
        jw.REFERENCE = self.ref
        jw.DISK_MAX_PCT = 99
        jw.DISK_MIN_FREE_GB = 0.0
        jw.WORK_MAX_MB = 10_000_000
        jw.CLONE_HEADROOM_MB = 0
        jw.STALE_UNLOCKED_SEC = 60
        jw._LOCKS.clear()

    def tearDown(self):
        # Release any locks held by this process so rmtree can proceed.
        for jid in list(jw._LOCKS):
            try:
                jw.cleanup(jid)
            except Exception:
                pass
        jw._LOCKS.clear()
        for k, v in self._orig.items():
            setattr(jw, k, v)
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_setup_creates_usable_git_workdir(self):
        dest = jw.setup(101)
        self.assertEqual(dest, self.work / "job-101")
        self.assertTrue(dest.is_dir())
        self.assertTrue(_git_ok(dest), "git -C work/job-101 should succeed after setup")
        # A mid-run git command must not see a missing dir.
        r = subprocess.run(["git", "-C", str(dest), "status", "--porcelain"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_second_setup_does_not_clobber_live_dir(self):
        dest = jw.setup(202)
        marker = dest / "MARKER"
        marker.write_text("owned-by-first\n")
        # Simulate another process: clear this-process lock table is wrong;
        # use a child that imports a fresh module state and calls setup(202).
        child = subprocess.run(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, %r); import job_worktree as jw; "
             "jw.WORK_ROOT = __import__('pathlib').Path(%r); "
             "jw.REFERENCE = jw.WORK_ROOT / 'CIOS'; "
             "jw.DISK_MAX_PCT = 99; jw.DISK_MIN_FREE_GB = 0.0; "
             "jw.WORK_MAX_MB = 10_000_000; jw.CLONE_HEADROOM_MB = 0; "
             "jw.setup(202)" % (str(HERE), str(self.work))],
            text=True, capture_output=True,
        )
        self.assertNotEqual(child.returncode, 0, "second setup must refuse a locked workdir")
        err = (child.stderr or "") + (child.stdout or "")
        self.assertIn("in use by another worker", err)
        self.assertTrue(dest.is_dir(), "live workdir must survive a second setup")
        self.assertTrue(marker.exists(), "second setup must not rmtree the live workdir")
        self.assertEqual(marker.read_text(), "owned-by-first\n")
        self.assertTrue(_git_ok(dest))

    def test_cleanup_from_non_owner_does_not_delete(self):
        dest = jw.setup(303)
        child = subprocess.run(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, %r); import job_worktree as jw; "
             "jw.WORK_ROOT = __import__('pathlib').Path(%r); "
             "jw.REFERENCE = jw.WORK_ROOT / 'CIOS'; "
             "jw.cleanup(303); "
             "import pathlib; "
             "assert pathlib.Path(%r).is_dir(), 'non-owner cleanup deleted live dir'"
             % (str(HERE), str(self.work), str(dest))],
            text=True, capture_output=True,
        )
        self.assertEqual(child.returncode, 0, child.stderr + child.stdout)
        self.assertTrue(dest.is_dir())
        self.assertTrue(_git_ok(dest))

    def test_owner_cleanup_removes_dir_cleanly(self):
        dest = jw.setup(404)
        self.assertTrue(dest.is_dir())
        jw.cleanup(404)
        self.assertFalse(dest.exists(), "owner cleanup should remove the workdir")
        r = subprocess.run(["git", "-C", str(dest), "status"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("cannot change to", (r.stderr or "").lower() + (r.stdout or "").lower())

    def test_parallel_different_jobs_do_not_cross_delete(self):
        a = jw.setup(501)
        b = jw.setup(502)
        (a / "A").write_text("a\n")
        (b / "B").write_text("b\n")
        jw.cleanup(501)
        self.assertFalse(a.exists())
        self.assertTrue(b.is_dir(), "cleanup of job-501 must not remove job-502")
        self.assertEqual((b / "B").read_text(), "b\n")
        self.assertTrue(_git_ok(b))
        jw.cleanup(502)
        self.assertFalse(b.exists())

    def test_prune_skips_locked_live_dir(self):
        dest = jw.setup(606)
        # Make it look old so prune would otherwise consider it.
        os.utime(dest, (time.time() - 3600, time.time() - 3600))
        pruned = jw.prune_stale()
        self.assertNotIn(606, pruned)
        self.assertTrue(dest.is_dir())

    def test_prune_removes_old_unlocked_leftover(self):
        leftover = self.work / "job-707"
        leftover.mkdir(parents=True)
        (leftover / "stale").write_text("x\n")
        os.utime(leftover, (time.time() - 3600, time.time() - 3600))
        # No lock held.
        self.assertNotIn(707, jw._LOCKS)
        pruned = jw.prune_stale()
        self.assertIn(707, pruned)
        self.assertFalse(leftover.exists())

    def test_rmtree_safe_handles_file_or_dir_without_isadirectory(self):
        d = self.work / "job-808"
        d.mkdir(parents=True)
        (d / "f").write_text("x\n")
        jw._rmtree_safe(d)
        self.assertFalse(d.exists())
        f = self.work / "job-809"
        f.write_text("iam-a-file\n")
        jw._rmtree_safe(f)
        self.assertFalse(f.exists())

    def test_setup_refuses_missing_reference(self):
        jw.REFERENCE = self.work / "missing-ref"
        with self.assertRaises(RuntimeError):
            jw.setup(910)


    def _commit_on_branch(self, repo: Path, branch: str, filename: str, content: str, message: str) -> str:
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.com"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "test"], check=True)
        subprocess.run(["git", "-C", str(repo), "checkout", "-q", "-B", branch], check=True)
        (repo / filename).write_text(content)
        subprocess.run(["git", "-C", str(repo), "add", filename], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", message], check=True)
        r = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            check=True, text=True, capture_output=True,
        )
        return r.stdout.strip()

    def test_local_commit_survives_cleanup_as_named_branch_in_parent(self):
        """ready-for-pr / local-only commits must remain reachable after worktree teardown."""
        dest = jw.setup(111)
        branch = "ec2/q-111-retention-test"
        sha = self._commit_on_branch(dest, branch, "retention.txt", "kept\n", "retain me")
        # Object is unique to the job clone until persist.
        self.assertTrue(dest.is_dir())
        jw.cleanup(111)
        self.assertFalse(dest.exists(), "owner cleanup should still remove the workdir")
        # Named branch must exist in the persistent parent repo.
        v = subprocess.run(
            ["git", "-C", str(self.ref), "rev-parse", "--verify", branch],
            text=True, capture_output=True,
        )
        self.assertEqual(v.returncode, 0, v.stderr or v.stdout)
        self.assertEqual(v.stdout.strip(), sha)
        # And via the refs/heads form required by the retention contract.
        v2 = subprocess.run(
            ["git", "-C", str(self.ref), "rev-parse", "--verify", f"refs/heads/{branch}"],
            text=True, capture_output=True,
        )
        self.assertEqual(v2.returncode, 0, v2.stderr or v2.stdout)
        self.assertEqual(v2.stdout.strip(), sha)
        typ = subprocess.run(
            ["git", "-C", str(self.ref), "cat-file", "-t", sha],
            text=True, capture_output=True, check=True,
        )
        self.assertEqual(typ.stdout.strip(), "commit")
        # Parent main must be untouched.
        main = subprocess.run(
            ["git", "-C", str(self.ref), "rev-parse", "--verify", "refs/heads/main"],
            text=True, capture_output=True, check=True,
        )
        head_msg = subprocess.run(
            ["git", "-C", str(self.ref), "log", "-1", "--format=%s", sha],
            text=True, capture_output=True, check=True,
        )
        self.assertEqual(head_msg.stdout.strip(), "retain me")
        self.assertNotEqual(main.stdout.strip(), sha)

    def test_cleanup_leaves_workdir_if_persist_cannot_verify(self):
        dest = jw.setup(112)
        branch = "ec2/q-112-must-keep"
        sha = self._commit_on_branch(dest, branch, "keep.txt", "x\n", "must keep")
        jw.REFERENCE = self.tmp / "missing-persistent-repo"
        with self.assertRaises(RuntimeError):
            jw.cleanup(112)
        self.assertTrue(dest.is_dir(), "workdir must survive a failed persist")
        self.assertTrue((dest / "keep.txt").is_file())
        # Job clone still has the commit; parent (original ref) does not yet.
        still = subprocess.run(
            ["git", "-C", str(dest), "rev-parse", "--verify", branch],
            text=True, capture_output=True,
        )
        self.assertEqual(still.returncode, 0)
        self.assertEqual(still.stdout.strip(), sha)

    def test_persist_retries_after_transient_verify_miss(self):
        """2026-12-02 #901: fetch landed the objects but the dest ref
        read missing at verify. Persist must retry, not fail the job."""
        dest = jw.setup(114)
        branch = "ec2/q-114-retry-persist"
        sha = self._commit_on_branch(dest, branch, "retry.txt", "z\n", "retry retain")
        real_git = jw._git
        state = {"fetches": 0}

        def flaky_git(repo, *args, **kw):
            r = real_git(repo, *args, **kw)
            if args and args[0] == "fetch" and state["fetches"] == 0:
                state["fetches"] += 1
                subprocess.run(
                    ["git", "-C", str(repo), "branch", "-D", branch],
                    capture_output=True, text=True,
                )
            return r

        jw._git = flaky_git
        try:
            persisted = jw.persist_job_refs(dest)
        finally:
            jw._git = real_git
        self.assertIn(branch, persisted)
        v = subprocess.run(
            ["git", "-C", str(self.ref), "rev-parse", "--verify", branch],
            text=True, capture_output=True,
        )
        self.assertEqual(v.returncode, 0, v.stderr or v.stdout)
        self.assertEqual(v.stdout.strip(), sha)

    def test_persist_dangling_object_fallback(self):
        """#2588: fetch lands the commit object but the dest ref never
        verifies (ref race). Persist must name the dangling object via
        update-ref instead of failing the job."""
        dest = jw.setup(115)
        branch = "ec2/q-115-dangling"
        sha = self._commit_on_branch(dest, branch, "dangle.txt", "d\n", "dangle retain")
        real_git = jw._git

        def ref_eating_git(repo, *args, **kw):
            r = real_git(repo, *args, **kw)
            if args and args[0] == "fetch":
                # Objects landed; the ref keeps vanishing (simulated race).
                subprocess.run(
                    ["git", "-C", str(repo), "branch", "-D", branch],
                    capture_output=True, text=True,
                )
            return r

        jw._git = ref_eating_git
        try:
            persisted = jw.persist_job_refs(dest)
        finally:
            jw._git = real_git
        self.assertIn(branch, persisted)
        v = subprocess.run(
            ["git", "-C", str(self.ref), "rev-parse", "--verify", branch],
            text=True, capture_output=True,
        )
        self.assertEqual(v.returncode, 0, v.stderr or v.stdout)
        self.assertEqual(v.stdout.strip(), sha)

    def test_prune_stale_persists_branch_before_delete(self):
        leftover = self.work / "job-113"
        # Build a real leftover clone without holding a lock.
        subprocess.run(
            ["git", "clone", "--local", str(self.ref), str(leftover)],
            check=True, capture_output=True,
        )
        branch = "ec2/q-113-pruned-but-kept"
        sha = self._commit_on_branch(leftover, branch, "pruned.txt", "y\n", "prune retain")
        os.utime(leftover, (time.time() - 3600, time.time() - 3600))
        self.assertNotIn(113, jw._LOCKS)
        pruned = jw.prune_stale()
        self.assertIn(113, pruned)
        self.assertFalse(leftover.exists())
        v = subprocess.run(
            ["git", "-C", str(self.ref), "rev-parse", "--verify", branch],
            text=True, capture_output=True,
        )
        self.assertEqual(v.returncode, 0, v.stderr or v.stdout)
        self.assertEqual(v.stdout.strip(), sha)


class PathGuardTests(unittest.TestCase):
    """Document the IsADirectoryError path: writing/reading WORK itself or a dir target."""

    def test_empty_or_dot_target_resolves_to_workdir(self):
        from pathlib import Path as P
        work = P("/tmp/job-473-fake")
        self.assertEqual(work / "", work)
        self.assertEqual(work / ".", work)

    def test_read_text_on_directory_is_isadirectoryerror(self):
        from pathlib import Path as P
        d = Path(tempfile.mkdtemp(prefix="jw-dir-"))
        try:
            with self.assertRaises(IsADirectoryError):
                d.read_text()
            with self.assertRaises(IsADirectoryError):
                d.write_text("nope\n")
        finally:
            d.rmdir()


if __name__ == "__main__":
    unittest.main(verbosity=2)
