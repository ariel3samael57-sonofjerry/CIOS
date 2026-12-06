"""Regressions for Borg chain deps leaks (2026-12-05).

1. cq split children (incl. doc kind) inherit parent deps.
2. deps_done(skip_stuck=True) skips genuinely stuck deps but never a
   deliberate park/gate (stuck state + future next_try_at).
Run: python3 queue/tests/test_borg_deps_regressions.py
"""
import sys, sqlite3, json, tempfile, re, pathlib
sys.path.insert(0, "queue")
import cq

src = open("queue/cq.py").read()
SCHEMA = re.search(r"SCHEMA\s*=\s*\"\"\"(.*?)\"\"\"", src, re.S).group(1)

def fresh():
    c = sqlite3.connect(tempfile.mktemp(suffix=".db")); c.row_factory = sqlite3.Row
    c.executescript(SCHEMA); return c

def test_split_propagates_deps():
    c = fresh()
    gid = cq.add_job(c, "gate", "S", "tiny", "doc", "TEST", 0, None, 0, [], {})
    c.execute("UPDATE jobs SET id=999 WHERE id=?", (gid,)); c.commit()
    spec = {"units": [{"name": "u1", "detail": "d"}, {"name": "u2", "detail": "c"}]}
    pid = cq.add_job(c, "parent", "M", "mid", "code", "TEST", 0, None, 0, [999], spec)
    plan = pathlib.Path(tempfile.mktemp(suffix=".tsv"))
    plan.write_text(f"CHILD\t{pid}\t1\tdoc\ttiny\t0\tdocs/x.md\tu1\tDoc child\n"
                    f"CHILD\t{pid}\t2\tcode\tmid\t1\tcode.py\tu2\tCode child\n")
    cq.apply_children(c, str(plan)); c.commit()
    kids = cq.children(c, pid)
    assert kids and all(json.loads(k["deps"])[0] == 999 for k in kids)

def test_skip_stuck_respects_parks():
    c = fresh()
    fid = cq.add_job(c, "faileddep", "S", "tiny", "code", "TEST", 0, None, 0, [], {})
    c.execute("UPDATE jobs SET state=\"failed\", next_try_at=0 WHERE id=?", (fid,))
    bid = cq.add_job(c, "parkeddep", "S", "tiny", "code", "TEST", 0, None, 0, [], {})
    c.execute("UPDATE jobs SET state=\"blocked-needs-bigger-model\", next_try_at=9999999999 WHERE id=?", (bid,))
    d1 = cq.add_job(c, "dep-on-failed", "S", "tiny", "code", "TEST", 0, None, 0, [fid], {})
    d2 = cq.add_job(c, "dep-on-parked", "S", "tiny", "code", "TEST", 0, None, 0, [bid], {})
    c.commit()
    assert cq.deps_done(c, cq.get(c, d1), skip_stuck=True) is True
    assert cq.deps_done(c, cq.get(c, d2), skip_stuck=True) is False
    assert cq.deps_done(c, cq.get(c, d1)) is False

if __name__ == "__main__":
    test_split_propagates_deps(); test_skip_stuck_respects_parks()
    print("ALL PASS")
