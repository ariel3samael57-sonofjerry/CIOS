#!/usr/bin/env python3
"""R10 doc-p1 dilution + R4 stale-doc exemption tests (2026-12-26)."""
import importlib.util, json, sqlite3, time, unittest

spec = importlib.util.spec_from_file_location(
    "csm", "/root/cios/bin/cios-system-manager.py")
csm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(csm)
NOW = 1_800_000_000.0
TH = dict(csm.DEFAULT_CONFIG["thresholds"])


def db_with(rows):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE jobs(id INTEGER PRIMARY KEY, parent_id INTEGER,
        seq INTEGER, milestone TEXT, morder INTEGER, title TEXT, slug TEXT,
        size TEXT, min_model TEXT, kind TEXT, state TEXT, deps TEXT,
        spec TEXT, paused INTEGER, attempts INTEGER, next_try_at REAL,
        branch TEXT, pr_url TEXT, pr_number INTEGER, log_dir TEXT,
        result TEXT, created_at REAL, updated_at REAL, priority INTEGER)""")
    for r in rows:
        d = dict(parent_id=None, seq=0, milestone="M0", morder=0, title="job",
                 slug="job", size="S", min_model="tiny", kind="code",
                 state="pending", deps="[]", spec='{"target":"x.py"}',
                 paused=0, attempts=0, next_try_at=0, branch=None,
                 pr_url=None, pr_number=None, log_dir=None, result="",
                 created_at=NOW - 3600, updated_at=NOW - 3600, priority=1)
        d.update(r)
        cols = ",".join(d)
        db.execute(f"INSERT INTO jobs({cols}) VALUES ({','.join('?' * len(d))})",
                   list(d.values()))
    return db


def rules(rows):
    findings, metrics = csm.decision_check(db_with(rows), NOW, TH)
    return findings, metrics


class DocP1(unittest.TestCase):
    def test_dilution_fires_above_25pct(self):
        rows = ([dict(id=i, kind="doc", title="Write doc section: design")
                 for i in range(1, 11)] +
                [dict(id=i, kind="code", title=f"Implement {i}")
                 for i in range(11, 31)])
        f, m = rules(rows)
        hit = [x for x in f if x["rule"] == "R10-doc-p1-dilution"]
        self.assertEqual(len(hit), 1)
        self.assertEqual(hit[0]["evidence"]["doc_p1_pending"], 10)
        self.assertAlmostEqual(m["doc_p1_share"], 10 / 30, places=3)

    def test_no_dilution_at_or_below_25pct(self):
        rows = ([dict(id=i, kind="doc", title="Write doc section: design")
                 for i in range(1, 6)] +
                [dict(id=i, kind="code", title=f"Implement {i}")
                 for i in range(6, 31)])
        f, m = rules(rows)
        self.assertFalse([x for x in f if x["rule"] == "R10-doc-p1-dilution"])
        self.assertEqual(m["doc_p1_pending"], 5)

    def test_r4_exempts_stale_doc_only(self):
        old = NOW - 72 * 3600
        rows = [
            dict(id=100, kind="code", state="split", priority=1, title="parent"),
            # stale doc child, de-prioritized: exempt
            dict(id=1, parent_id=100, kind="doc", priority=0,
                 title="Write doc section: design", created_at=old),
            # fresh doc child: still an orphan
            dict(id=2, parent_id=100, kind="doc", priority=0,
                 title="Write doc section: design", created_at=NOW - 3600),
            # stale code child: never exempt
            dict(id=3, parent_id=100, kind="code", priority=0,
                 title="Implement thing", created_at=old),
            # stale doc gating a security dependent: not exempt
            dict(id=4, parent_id=100, kind="doc", priority=0,
                 title="Write doc section: design", created_at=old),
            dict(id=5, kind="code", priority=1, morder=-10,
                 title="Implement: OTAN collector", deps=json.dumps([4])),
            # stale forex-titled doc: protected, not exempt
            dict(id=6, parent_id=100, kind="doc", priority=0,
                 title="Forex design doc", created_at=old),
        ]
        f, _ = rules(rows)
        orphans = {x["key"] for x in f if x["rule"] == "R4-priority-orphan"}
        self.assertEqual(orphans, {"2", "3", "4", "6"})

    def test_is_stale_doc_boundaries(self):
        old = NOW - 49 * 3600
        self.assertTrue(csm.is_stale_doc("doc", "Write doc section: design", old, NOW, 48))
        self.assertFalse(csm.is_stale_doc("doc", "Write doc section: design", NOW - 47 * 3600, NOW, 48))
        self.assertFalse(csm.is_stale_doc("code", "Write doc section: design", old, NOW, 48))
        self.assertFalse(csm.is_stale_doc("doc", "OTAN design doc", old, NOW, 48))
        self.assertFalse(csm.is_stale_doc("ops", "restart service", old, NOW, 48))


if __name__ == "__main__":
    unittest.main(verbosity=2)
