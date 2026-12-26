#!/usr/bin/env python3
"""Decision-rule tests 2026-12-26. Run in queue dir. Each rule fails on old logic."""
import json, os, sqlite3, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["CIOS_SPEC_GATE"] = "correct"
import cq, spec_gate

def memdb():
    c = sqlite3.connect(":memory:"); c.row_factory = sqlite3.Row
    c.executescript(cq.SCHEMA); return c

fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

# 1 classify
check("format: diff does not apply", cq.classify_failure("diff does not apply: x") == "format")
check("format: already exists", cq.classify_failure("patch creates file which already exists") == "format")
check("format: section present", cq.classify_failure("section already present") == "format")
check("capability: host gate", cq.classify_failure("host gate failed: tests") == "capability")

# 2 large cap
f, r = spec_gate.validate_spec(title="t", size="S", min_model="large", kind="code",
    spec={"target": "a/b.py", "detail": "edit a/b.py Acceptance: x Evidence: y"}, tree={"a/b.py"})
check("large capped to mid w/o justification", f["min_model"] == "mid")
f, r = spec_gate.validate_spec(title="t", size="S", min_model="large", kind="code",
    spec={"target": "a/b.py", "large_justification": "cross-cutting security audit across all hosts", "detail": "edit Acceptance: x Evidence: y"}, tree={"a/b.py"})
check("large kept with justification", f["min_model"] == "large")

# 6 duplicate/already-exists
f, r = spec_gate.validate_spec(title="create doc", size="S", min_model="tiny", kind="doc",
    spec={"target": "docs/x.md", "detail": "create docs/x.md Acceptance: x Evidence: y"}, tree={"docs/x.md"})
check("edit_existing flagged", f["spec"].get("edit_existing") is True)

# 3 export_units S with 2 units
c = memdb()
cq.add_job(c, "S parent", size="S", min_model="tiny", kind="code",
           spec={"target": "a/b.py", "detail": "Acceptance: x Evidence: y",
                 "units": [{"type": "code", "name": "u1", "target": "a/b.py"},
                           {"type": "code", "name": "u2", "target": "a/c.py"}]}, gate="off")
import tempfile, pathlib
with tempfile.TemporaryDirectory() as d:
    pp = pathlib.Path(d) / "units.tsv"; cq.export_units(c, pp)
    check("S with 2 units exported for decomposition", "u1" in pp.read_text() and "u2" in pp.read_text())

# 4 retry resets large
c = memdb()
jid = cq.add_job(c, "big", size="S", min_model="mid", kind="code",
                 spec={"target": "a/b.py", "detail": "Acceptance: x Evidence: y"}, gate="off")
c.execute("UPDATE jobs SET min_model='large', state='blocked-needs-bigger-model' WHERE id=?", (jid,))
old, new = cq.retry_job(c, jid)
check("retry large->mid", (old, new) == ("large", "mid") and cq.get(c, jid)["state"] == "pending")
c.execute("UPDATE jobs SET min_model='large', state='blocked-needs-bigger-model' WHERE id=?", (jid,))
old, new = cq.retry_job(c, jid, keep_model=True)
check("retry --keep-model keeps large", new == "large")

# 5 blocked_report
c = memdb()
jid = cq.add_job(c, "stuck", size="S", min_model="mid", kind="code",
                 spec={"target": "a/b.py", "detail": "Acceptance: x Evidence: y"}, gate="off")
c.execute("UPDATE jobs SET state='blocked-needs-bigger-model', updated_at=? WHERE id=?",
          (time.time() - 30 * 3600, jid))
rep = cq.blocked_report(c, threshold_hours=6)
check("blocked>6h flagged decomposition/Muse", len(rep) == 1 and rep[0]["flag"].startswith("needs-decomposition"))

# watchdog metrics helper (in cq)
check("watchdog fn exists", hasattr(cq, "watchdog_metrics"))
if hasattr(cq, "watchdog_metrics"):
    m = cq.watchdog_metrics(c)
    check("watchdog: blocked>24h counted", m["blocked_over_24h"] == 1)
    check("watchdog: zero-attempt blocked key", "blocked_zero_attempts" in m)
    check("watchdog: format escalations key", m["format_failure_escalations"] == 0)

print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
