#!/usr/bin/env python3
"""#17280: ready-row integrity -- verify-before-ready, attempt cap +
quarantine, lock timeout < push timeout, head-of-line progress."""
import os, sqlite3, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("CIOS_QUEUE_ROOT", tempfile.mkdtemp())
import pr_hold


def fresh_db():
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, morder INTEGER DEFAULT 0,"
              " state TEXT, updated_at REAL, pr_url TEXT, pr_number INTEGER,"
              " branch TEXT, result TEXT)")
    pr_hold.ensure_schema(c)
    return c


def status_of(c, rid):
    return c.execute("SELECT status, attempts, note FROM ready_for_pr WHERE id=?",
                     (rid,)).fetchone()


class QueueReadyVerify(unittest.TestCase):
    def test_unverified_branch_is_unpushed_not_ready(self):
        c = fresh_db()
        rid = pr_hold.queue_ready(
            "colab-ingest", "ec2/q-1-x", sha="a" * 40, c=c,
            remote_fn=lambda b, s: (False, "", "branch not on remote"))
        st, att, note = status_of(c, rid)
        self.assertEqual(st, "unpushed")
        self.assertIn("not on remote", note)

    def test_verified_branch_is_ready(self):
        c = fresh_db()
        rid = pr_hold.queue_ready(
            "worker", "ec2/q-2-x", sha="b" * 40, c=c,
            remote_fn=lambda b, s: (True, s, "verified on remote"))
        self.assertEqual(status_of(c, rid)[0], "ready")

    def test_sha_mismatch_is_unpushed(self):
        c = fresh_db()
        rid = pr_hold.queue_ready(
            "worker", "ec2/q-3-x", sha="c" * 40, c=c,
            remote_fn=lambda b, s: (False, "d" * 40, "remote sha != expected"))
        self.assertEqual(status_of(c, rid)[0], "unpushed")

    def test_verify_exception_fails_closed_to_unpushed(self):
        c = fresh_db()
        def boom(b, s):
            raise RuntimeError("ls-remote died")
        rid = pr_hold.queue_ready("worker", "ec2/q-4-x", sha="e" * 40,
                                  c=c, remote_fn=boom)
        self.assertEqual(status_of(c, rid)[0], "unpushed")

    def test_requeue_verified_resets_quarantine(self):
        c = fresh_db()
        rid = pr_hold.queue_ready(
            "worker", "ec2/q-5-x", sha="f" * 40, c=c,
            remote_fn=lambda b, s: (False, "", "not on remote"))
        c.execute("UPDATE ready_for_pr SET status='quarantined', attempts=3 WHERE id=?", (rid,))
        c.commit()
        rid2 = pr_hold.queue_ready(
            "worker", "ec2/q-5-x", sha="f" * 40, c=c,
            remote_fn=lambda b, s: (True, s, "verified"))
        self.assertEqual(rid, rid2)
        st, att, _ = status_of(c, rid)
        self.assertEqual((st, att), ("ready", 0))


class VerifyRemoteBranch(unittest.TestCase):
    def _runner(self, url, ls_out, ls_rc=0):
        class R:
            pass
        def run(args, capture_output=True, text=True, timeout=None):
            r = R(); r.returncode = 0; r.stdout = ""; r.stderr = ""
            if "get-url" in args:
                r.stdout = url + "\n"
            elif "ls-remote" in args:
                r.returncode = ls_rc; r.stdout = ls_out
            return r
        return run

    def test_local_origin_rejected(self):
        ok, _, msg = pr_hold.verify_remote_branch(
            "ec2/q-1", "a" * 40, repo="/tmp/x",
            runner=self._runner("/root/cios/queue/work/CIOS", ""))
        self.assertFalse(ok)
        self.assertIn("not GitHub", msg)

    def test_match_and_mismatch(self):
        sha = "a" * 40
        run = self._runner("https://github.com/o/r.git",
                           "%s\trefs/heads/ec2/q-1\n" % sha)
        self.assertTrue(pr_hold.verify_remote_branch("ec2/q-1", sha, repo="/tmp/x", runner=run)[0])
        self.assertFalse(pr_hold.verify_remote_branch("ec2/q-1", "b" * 40, repo="/tmp/x", runner=run)[0])
        self.assertFalse(pr_hold.verify_remote_branch("ec2/q-absent", sha, repo="/tmp/x", runner=run)[0])


class ResumeQuarantine(unittest.TestCase):
    def _cfg(self):
        import configparser
        cfg = configparser.ConfigParser()
        cfg["github"] = {"pr_resume_max_per_day": "50"}
        return cfg

    def test_head_of_line_failure_does_not_block_next_row(self):
        c = fresh_db()
        bad = pr_hold.queue_ready("s", "ec2/bad", sha="a" * 40, c=c,
                                  remote_fn=lambda b, s: (True, s, "ok"))
        good = pr_hold.queue_ready("s", "ec2/good", sha="b" * 40, c=c,
                                   remote_fn=lambda b, s: (True, s, "ok"))
        msg = pr_hold.resume_batch(
            cfg=self._cfg(), c=c,
            push_fn=lambda item: (item["branch"] == "ec2/good", "push failed: behind"),
            gh_fn=lambda m, p, body=None: (201, {"number": 42, "html_url": "u",
                                                 "head": {"sha": "b" * 40}}))
        self.assertIn("#42", msg)
        self.assertEqual(status_of(c, good)[0], "pr-opened")
        st, att, _ = status_of(c, bad)
        self.assertEqual((st, att), ("ready", 1))

    def test_quarantine_after_three_failures(self):
        c = fresh_db()
        rid = pr_hold.queue_ready("s", "ec2/bad", sha="a" * 40, c=c,
                                  remote_fn=lambda b, s: (False, "", "no"))
        for _ in range(3):
            pr_hold.resume_batch(cfg=self._cfg(), c=c,
                                 push_fn=lambda item: (False, "push failed"),
                                 gh_fn=lambda m, p, body=None: (201, {"number": 1}))
        st, att, note = status_of(c, rid)
        self.assertEqual((st, att), ("quarantined", 3))
        self.assertIn("quarantined after 3", note)
        # 4th pass: row is no longer selected at all
        calls = []
        pr_hold.resume_batch(cfg=self._cfg(), c=c,
                             push_fn=lambda item: calls.append(item) or (False, "x"),
                             gh_fn=lambda m, p, body=None: (201, {"number": 1}))
        self.assertEqual(calls, [])

    def test_rate_limit_stops_without_burning_attempt(self):
        c = fresh_db()
        rid = pr_hold.queue_ready("s", "ec2/rl", sha="a" * 40, c=c,
                                  remote_fn=lambda b, s: (True, s, "ok"))
        pr_hold.resume_batch(cfg=self._cfg(), c=c,
                             push_fn=lambda item: (True, "pushed"),
                             gh_fn=lambda m, p, body=None: (403, {"message": "rate limit"}))
        st, att, _ = status_of(c, rid)
        self.assertEqual((st, att), ("ready", 0))


class Timeouts(unittest.TestCase):
    def test_lock_timeout_below_push_timeout(self):
        self.assertEqual(pr_hold.PUSH_TIMEOUT_SEC, 60)
        self.assertLess(pr_hold.LOCK_TIMEOUT_SEC, pr_hold.PUSH_TIMEOUT_SEC)
        self.assertEqual(pr_hold.MAX_ROW_ATTEMPTS, 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
