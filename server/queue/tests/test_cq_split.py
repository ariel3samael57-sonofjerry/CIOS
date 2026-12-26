"""Regression tests for cq split of code parents (queue job #2504).

Defect (b76 verify, 2026-12-05): a code parent split into a single
kind=doc design child, and rollup closed the parent done on the doc
landing alone. Run: python3 server/queue/tests/test_cq_split.py
"""
import importlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

QDIR = Path(__file__).resolve().parents[1]


def fresh_cq(tmp):
    os.environ["CIOS_QUEUE_ROOT"] = tmp
    # Split/rollup logic is under test, not spec gate 1 (which may
    # legitimately resize/rekind the fixture jobs).
    os.environ["CIOS_SPEC_GATE"] = "off"
    sys.path.insert(0, str(QDIR))
    import cq
    cq = importlib.reload(cq)
    return cq


class SplitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cq = fresh_cq(self.tmp.name)
        self.c = self.cq.db()

    def tearDown(self):
        self.c.close()
        self.tmp.cleanup()

    def plan(self, lines):
        p = Path(self.tmp.name) / "plan.tsv"
        p.write_text("\n".join(lines) + "\n")
        return p

    def parent(self, kind="code", mm="mid", deps=None):
        spec = {"target": "kernel/block.c", "detail": "Add flush.", "units": [{"type": "doc", "name": "design"}]}
        return self.cq.add_job(self.c, "Block flush", "M", mm, kind, "DRIVERS", 3, deps=deps or [], spec=spec)

    def kids(self, pid):
        return self.cq.children(self.c, pid)

    def test_design_only_code_parent_gets_implementation_child(self):
        dep = self.cq.add_job(self.c, "prereq", "S", "tiny", "code")
        pid = self.parent(deps=[dep])
        made = self.cq.apply_children(self.c, self.plan(
            [f"CHILD\t{pid}\t1\tdoc\ttiny\t0\tdocs/block.md\tdesign\tWrite doc section: design"]))
        self.assertEqual(made, 2)
        ks = self.kids(pid)
        self.assertEqual([k["kind"] for k in ks], ["doc", "code"])
        impl = ks[1]
        self.assertEqual(impl["title"], "Implement: Block flush")
        self.assertEqual(impl["size"], "S")
        self.assertEqual(impl["min_model"], "mid")
        self.assertGreater(impl["seq"], ks[0]["seq"])
        deps = json.loads(impl["deps"])
        self.assertIn(ks[0]["id"], deps)       # real id of the design child, not its seq
        self.assertIn(dep, deps)               # parent deps carried over
        spec = json.loads(impl["spec"])
        self.assertEqual(spec["target"], "kernel/block.c")
        self.assertIn("Block flush", spec["detail"])
        self.assertIn("Acceptance", spec["detail"])
        p = self.cq.get(self.c, pid)
        self.assertEqual(p["state"], "split")
        self.assertIn("2 S jobs", p["result"])

    def test_code_parent_with_code_child_gets_no_extra_child(self):
        pid = self.parent()
        made = self.cq.apply_children(self.c, self.plan([
            f"CHILD\t{pid}\t1\tdoc\ttiny\t0\tdocs/block.md\tdesign\tdesign",
            f"CHILD\t{pid}\t2\tcode\tmid\t1\tkernel/block.c\timpl\tflush impl"]))
        self.assertEqual(made, 2)
        self.assertEqual([k["kind"] for k in self.kids(pid)], ["doc", "code"])

    def test_doc_parent_unchanged(self):
        pid = self.parent(kind="doc")
        made = self.cq.apply_children(self.c, self.plan(
            [f"CHILD\t{pid}\t1\tdoc\ttiny\t0\tdocs/x.md\tdesign\tdesign"]))
        self.assertEqual(made, 1)

    def test_rollup_keeps_code_parent_split_on_doc_only_landing(self):
        pid = self.parent()
        self.cq.add_job(self.c, "design", "S", "tiny", "doc", parent_id=pid, seq=1, state="done")
        self.cq.set_state(self.c, pid, "split")
        self.cq.rollup(self.c)
        self.assertEqual(self.cq.get(self.c, pid)["state"], "split")

    def test_rollup_closes_code_parent_when_impl_landed(self):
        pid = self.parent()
        self.cq.add_job(self.c, "design", "S", "tiny", "doc", parent_id=pid, seq=1, state="done")
        impl = self.cq.add_job(self.c, "impl", "S", "mid", "code", parent_id=pid, seq=2, state="pending")
        self.cq.set_state(self.c, pid, "split")
        self.cq.rollup(self.c)
        self.assertEqual(self.cq.get(self.c, pid)["state"], "split")
        self.c.execute("UPDATE jobs SET state='ready-for-pr' WHERE id=?", (impl,))
        self.cq.rollup(self.c)
        # Proof-gated rollup (live cq): ready-for-pr never closes a parent.
        self.assertEqual(self.cq.get(self.c, pid)["state"], "split")
        self.c.execute("UPDATE jobs SET state='done' WHERE id=?", (impl,))
        self.cq.rollup(self.c)
        self.assertEqual(self.cq.get(self.c, pid)["state"], "done")

    def test_rollup_doc_parent_still_needs_all_done(self):
        pid = self.parent(kind="doc")
        a = self.cq.add_job(self.c, "a", "S", "tiny", "doc", parent_id=pid, seq=1, state="done")
        self.cq.add_job(self.c, "b", "S", "tiny", "doc", parent_id=pid, seq=2, state="ready-for-pr")
        self.cq.set_state(self.c, pid, "split")
        self.cq.rollup(self.c)
        self.assertEqual(self.cq.get(self.c, pid)["state"], "split")
        self.c.execute("UPDATE jobs SET state='done' WHERE parent_id=?", (pid,))
        self.cq.rollup(self.c)
        self.assertEqual(self.cq.get(self.c, pid)["state"], "done")
        self.assertTrue(a)

    def test_single_rollup_definition(self):
        src = (QDIR / "cq.py").read_text()
        self.assertEqual(src.count("\ndef rollup("), 1)


if __name__ == "__main__":
    unittest.main()
