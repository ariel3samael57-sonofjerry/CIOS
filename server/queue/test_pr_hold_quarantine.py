"""Quarantine / verify-push / zombie tests for pr_hold (2026-12-26 C3).

Run: python3 -m pytest test_pr_hold_quarantine.py -q
Uses a temp queue.db + fake push/gh; never touches GitHub or queue.db.
"""
import os, sqlite3, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Isolate lock/config paths from the live queue (resume lock contention).
os.environ.setdefault("CIOS_QUEUE_ROOT", tempfile.mkdtemp(prefix="c3-test-"))
import pr_hold


def make_db(tmp):
    p = Path(tmp) / "queue.db"
    c = sqlite3.connect(str(p)); c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE jobs(id INTEGER PRIMARY KEY, state TEXT, "
              "updated_at REAL, result TEXT, pr_url TEXT, pr_number INTEGER, "
              "branch TEXT, morder INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT)")
    c.execute("CREATE TABLE events(id INTEGER PRIMARY KEY, job_id INTEGER, "
              "ts REAL, msg TEXT)")
    pr_hold.ensure_schema(c)
    return c


def add_ready(c, job_id, branch, note=""):
    c.execute("INSERT INTO jobs(id,state,updated_at) VALUES(?,?,?)",
              (job_id, "ready-for-pr", time.time()))
    cur = c.execute(
        "INSERT INTO ready_for_pr(source,job_id,branch,title,queued_at,"
        "status,note) VALUES('test',?,?,?,?,'ready',?)",
        (job_id, branch, "t", time.time(), note))
    c.commit()
    return cur.lastrowid


CFG = None  # load_cfg defaults are fine; gh/push are faked


def test_quarantine_after_3_failures_and_job_needs_review():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        rid = add_ready(c, 1, "ec2/q-1-x")
        fail = lambda item: (False, "push failed: boom")
        for i in range(3):
            pr_hold.resume_batch(c=c, push_fn=fail,
                                 gh_fn=lambda *a: (500, {}), limit=10)
        row = c.execute("SELECT * FROM ready_for_pr WHERE id=?", (rid,)).fetchone()
        assert row["status"] == "quarantined", dict(row)
        assert row["attempts"] == 3
        assert "quarantined after 3" in row["quarantine_reason"]
        job = c.execute("SELECT state FROM jobs WHERE id=1").fetchone()
        assert job[0] == "needs-review"
        # 4th batch must not retry the quarantined row
        msg = pr_hold.resume_batch(c=c, push_fn=fail,
                                   gh_fn=lambda *a: (500, {}), limit=10)
        assert "attempted 0" in msg, msg


def test_head_of_line_failure_does_not_block_recoverable():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        add_ready(c, 1, "ec2/q-1-bad")
        add_ready(c, 2, "ec2/q-2-good")
        def push(item):
            return (False, "push failed") if "bad" in item["branch"] else (True, "pushed")
        def gh(method, path, body=None):
            return 201, {"number": 42, "html_url": "u", "head": {"sha": "abc"}}
        msg = pr_hold.resume_batch(c=c, push_fn=push, gh_fn=gh, limit=10)
        assert "opened #42" in msg, msg
        assert c.execute("SELECT state FROM jobs WHERE id=2").fetchone()[0] == "review"


def test_403_stops_wave_without_counting_attempt():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        rid = add_ready(c, 1, "ec2/q-1-x")
        add_ready(c, 2, "ec2/q-2-y")
        calls = []
        def gh(method, path, body=None):
            calls.append(path)
            return 403, {"message": "secondary rate limit"}
        msg = pr_hold.resume_batch(c=c, push_fn=lambda i: (True, "pushed"),
                                   gh_fn=gh, limit=10)
        assert "throttled HTTP 403" in msg, msg
        assert len(calls) == 1  # second row never attempted
        row = c.execute("SELECT attempts,status FROM ready_for_pr WHERE id=?",
                        (rid,)).fetchone()
        assert row["attempts"] in (0, None) and row["status"] == "ready"


def test_no_commits_quarantines_immediately():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        rid = add_ready(c, 1, "ec2/q-1-x")
        gh = lambda *a: (422, {"message": "Validation Failed",
                               "errors": [{"message": "No commits between main and x"}]})
        # detail string must contain the phrase; pr dict repr carries it
        msg = pr_hold.resume_batch(c=c, push_fn=lambda i: (True, "pushed"),
                                   gh_fn=gh, limit=10)
        row = c.execute("SELECT status FROM ready_for_pr WHERE id=?", (rid,)).fetchone()
        assert row[0] == "quarantined", msg


def test_already_exists_adopts_existing_pr():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        rid = add_ready(c, 1, "ec2/q-1-x")
        def gh(method, path, body=None):
            if method == "POST":
                return 422, {"message": "A pull request already exists for x"}
            return 200, [{"number": 77, "html_url": "u77", "head": {"sha": "s"}}]
        msg = pr_hold.resume_batch(c=c, push_fn=lambda i: (True, "pushed"),
                                   gh_fn=gh, limit=10)
        row = c.execute("SELECT status,pr_number FROM ready_for_pr WHERE id=?",
                        (rid,)).fetchone()
        assert row["status"] == "pr-opened" and row["pr_number"] == 77, msg


def test_push_exception_does_not_crash_wave():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        add_ready(c, 1, "ec2/q-1-x")
        def boom(item):
            raise TimeoutError("simulated")
        msg = pr_hold.resume_batch(c=c, push_fn=boom,
                                   gh_fn=lambda *a: (500, {}), limit=10)
        assert "no PR opened" in msg, msg


def test_batch_row_cap_bounds_lock_hold():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        for i in range(1, 8):
            add_ready(c, i, "ec2/q-%d-x" % i)
        msg = pr_hold.resume_batch(c=c, push_fn=lambda i: (False, "push failed"),
                                   gh_fn=lambda *a: (500, {}), limit=10,
                                   max_rows=3)
        assert "attempted 3" in msg, msg


def test_reconcile_zombies_requeue_and_quarantine():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        # recoverable: branch on origin
        c.execute("INSERT INTO jobs(id,state,updated_at) VALUES(1,'ready-for-pr',?)", (time.time(),))
        c.execute("INSERT INTO ready_for_pr(source,job_id,branch,queued_at,status,note) "
                  "VALUES('t',1,'ec2/q-1-live',?,'skipped','retired dead row: local branch missing')",
                  (time.time(),))
        # dead: branch nowhere
        c.execute("INSERT INTO jobs(id,state,updated_at) VALUES(2,'ready-for-pr',?)", (time.time(),))
        c.execute("INSERT INTO ready_for_pr(source,job_id,branch,queued_at,status,note) "
                  "VALUES('t',2,'ec2/q-2-dead',?,'skipped','retired dead row: local branch missing')",
                  (time.time(),))
        # orphan job, no row
        c.execute("INSERT INTO jobs(id,state,updated_at) VALUES(3,'ready-for-pr',?)", (time.time(),))
        c.commit()
        out = pr_hold.reconcile_zombies(c, origin_branches={"ec2/q-1-live"},
                                        local_branches=set())
        assert out["requeued"] == 1 and out["quarantined"] == 1, out
        assert c.execute("SELECT status FROM ready_for_pr WHERE job_id=1").fetchone()[0] == "ready"
        assert c.execute("SELECT status FROM ready_for_pr WHERE job_id=2").fetchone()[0] == "quarantined"
        assert c.execute("SELECT state FROM jobs WHERE id=2").fetchone()[0] == "needs-review"
        assert c.execute("SELECT state FROM jobs WHERE id=3").fetchone()[0] == "needs-review"
        assert c.execute("SELECT state FROM jobs WHERE id=1").fetchone()[0] == "ready-for-pr"
        # idempotent
        out2 = pr_hold.reconcile_zombies(c, origin_branches={"ec2/q-1-live"},
                                         local_branches=set())
        assert out2["requeued"] == 0 and out2["quarantined"] == 0, out2


def test_pr_status_counts():
    with tempfile.TemporaryDirectory() as tmp:
        c = make_db(tmp)
        add_ready(c, 1, "ec2/q-1-x")
        st = pr_hold.pr_status(c)
        assert st["ready_rows"] == 1 and st["quarantined_rows"] == 0
        assert st["jobs_ready_for_pr"] == 1
