#!/usr/bin/env python3
"""Patch #2 for /root/cios/queue/worker.py (three-worker plan, 2026-11-30).

Phase-2 attempt 1 showed the EARLY load-guard return (exit 78, before the
job loop) also needs to release a forced (--job) claim: all three workers
tripped it at 01:08:08 EST and the claims sat in 'running' until the
stale-requeue chore freed them ~70s later. Release immediately instead.

Anchor must occur exactly once or the script aborts without writing.
Backup already exists from patch #1; do not overwrite it.
"""
from pathlib import Path

P = Path("/root/cios/queue/worker.py")
text = P.read_text()
orig = text

old = '''    if not ok_g:
        cq.meta_set(c, "last_cycle", f"{STAMP} skipped load-guard"); c.commit()
        try:
            from policy_guard import LOAD_GUARD_SKIP_EXIT
        except Exception:
            LOAD_GUARD_SKIP_EXIT = 78
        return LOAD_GUARD_SKIP_EXIT'''
new = '''    if not ok_g:
        cq.meta_set(c, "last_cycle", f"{STAMP} skipped load-guard"); c.commit()
        if "--job" in sys.argv:
            # The wrapper claimed this job atomically just before launch;
            # release it now instead of leaving it stuck in 'running'
            # (the stale-requeue chore would free it later, but at once
            # is cleaner and keeps the job available to the next worker).
            try:
                _fj = int(sys.argv[sys.argv.index("--job") + 1])
                _jr = cq.get(c, _fj)
                if _jr and _jr["state"] == "running":
                    cq.set_state(c, _fj, "pending", result="released: load guard tripped after claim")
                    c.commit()
                    log(f"released claim on #{_fj} (load guard)")
            except Exception as _e:
                log(f"claim release failed: {type(_e).__name__}")
        try:
            from policy_guard import LOAD_GUARD_SKIP_EXIT
        except Exception:
            LOAD_GUARD_SKIP_EXIT = 78
        return LOAD_GUARD_SKIP_EXIT'''

n = text.count(old)
assert n == 1, f"early-guard anchor occurs {n}x, expected 1"
text = text.replace(old, new)
assert text != orig
P.write_text(text)
print("patched worker.py (early-guard claim release)")
