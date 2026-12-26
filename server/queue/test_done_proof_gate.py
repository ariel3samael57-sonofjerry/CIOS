#!/usr/bin/env python3
"""DONE-PROOF gate + rollup + recurrence breaker tests (C4 2026-12-26)."""
import os, sys, tempfile, time
os.environ["CIOS_QUEUE_ROOT"] = tempfile.mkdtemp(prefix="cqtest-")
sys.path.insert(0, "/root/cios/queue")
import cq
c = cq.db()
def mk(title, kind="code", parent=None, spec=None):
    return cq.add_job(c, title, "S", "tiny", kind, "M0", 0, parent, 0, [], spec or {"target": "x.py"}, gate=None)
# code merge without CI/proof -> merged-unproven
a = mk("code job a"); assert cq.set_state(c, a, "done", result="squash-merged abc1234") == "merged-unproven"
# code with CI success -> done
b = mk("code job b"); assert cq.set_state(c, b, "done", result="squash-merged abc; CI CI=success") == "done"
# ops with CI only -> merged-unproven (needs live proof); with proof -> done
o = mk("ops job", "ops"); assert cq.set_state(c, o, "done", result="squash-merged abc; CI CI=success") == "merged-unproven"
assert cq.set_state(c, o, "done", result="proof: systemctl timer exit 0, sha256 match") == "done"
# waiver closes
w = mk("SEC-thing", "doc"); assert cq.set_state(c, w, "done", result="merged") == "merged-unproven"
assert cq.set_state(c, w, "done", result="waiver: doc-only, no live surface") == "done"
# doc exempt
d = mk("write doc", "doc"); assert cq.set_state(c, d, "done", result="merged") == "done"
# parent rollup: ready-for-pr child does NOT close; done child does
p = mk("parent", "code"); cq.set_state(c, p, "split")
ch = mk("child", "code", parent=p); cq.set_state(c, ch, "ready-for-pr"); cq.rollup(c)
assert cq.get(c, p)["state"] == "split", cq.get(c, p)
cq.set_state(c, ch, "done", result="squash-merged x; CI CI=success"); cq.rollup(c)
assert cq.get(c, p)["state"] == "done"
# recurrence breaker: 3rd same-cause repair paused
ids = [mk(f"repair false-done stub {i}", "code", spec={"target": "security/x.py", "detail": "false-done stub"}) for i in range(3)]
assert cq.get(c, ids[2])["paused"] == 1, [cq.get(c, i)["paused"] for i in ids]
print("ALL PASS", cq.watchdog_metrics(c))
