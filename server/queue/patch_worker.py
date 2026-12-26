#!/usr/bin/env python3
"""Patch /root/cios/queue/worker.py for the three-worker plan (2026-11-30).

Three minimal, guarded changes; each anchor must occur exactly once or the
script aborts without writing. Run on Ubuntu as root. Backs up first.
Does NOT touch the load guard, trading state, keys, or PaperGuard.

1. STAMP gains the PID, so two workers starting in the same second never
   share a RUN dir (plan snapshot / model-reply clobber).
2. run_one() claims atomically: the pending->running transition becomes one
   conditional UPDATE. A --job worker (claimed atomically by its wrapper
   just before launch) may start from 'pending' or 'running'; a full-cycle
   pick may only start from 'pending'. Anything else -> "skipped-claimed"
   instead of duplicating another worker's job.
3. _mesh_job_main(): if the load guard trips before a forced (--job) job
   runs, release that job's claim back to pending instead of leaving it
   stuck in 'running' until the 2h reset.
"""
import sys
from pathlib import Path

P = Path("/root/cios/queue/worker.py")
BACKUP = Path("/root/cios/queue/worker.py.bak-20261130-3workers")

text = P.read_text()
orig = text

def replace_once(old, new, label):
    global text
    n = text.count(old)
    assert n == 1, f"{label}: anchor occurs {n}x, expected 1"
    text = text.replace(old, new)

# 1. PID-suffixed STAMP
replace_once(
    'STAMP = time.strftime("%Y-%m-%dT%H%M%S-ET")',
    'STAMP = time.strftime("%Y-%m-%dT%H%M%S-ET") + "-p%d" % os.getpid()',
    "STAMP",
)

# 2. Atomic claim guard in run_one()
old_run = '''    branch = f"ec2/q-{jid}-{job['slug']}"[:80]
    cq.set_state(c, jid, "running", branch=branch, log_dir=str(RUN), attempts=job["attempts"] + 1); c.commit()
    job = cq.get(c, jid)'''
new_run = '''    branch = f"ec2/q-{jid}-{job['slug']}"[:80]
    # Atomic claim guard (three-worker plan 2026-11-30): a full-cycle pick is
    # only a SELECT, so re-check the state here in ONE conditional UPDATE.
    # A --job worker was claimed atomically by its wrapper just before
    # launch, so it may start from 'pending' or 'running'. Anything else
    # means another worker already owns this job (or it finished): skip
    # instead of duplicating the work.
    _allowed = ("pending", "running") if "--job" in sys.argv else ("pending",)
    _cur = c.execute(
        "UPDATE jobs SET state='running', updated_at=?, branch=?, log_dir=?, attempts=? "
        "WHERE id=? AND state IN (%s)" % ",".join("?" * len(_allowed)),
        (time.time(), branch, str(RUN), job["attempts"] + 1, jid, *_allowed))
    if _cur.rowcount != 1:
        c.rollback()
        log(f"#{jid} already claimed/finished (state={job['state']}); skipping duplicate run")
        return "skipped-claimed"
    c.execute("INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)",
              (jid, time.time(), "state=running claimed-by=worker-run-one"))
    c.commit()
    job = cq.get(c, jid)'''
replace_once(old_run, new_run, "run_one claim guard")

# 3. Release a forced claim when the load guard trips before the job runs.
old_guard = '''        ok_g, gmsg = load_guard_ok()
        if not ok_g:
            log(gmsg)
            break'''
new_guard = '''        ok_g, gmsg = load_guard_ok()
        if not ok_g:
            log(gmsg)
            if force_job is not None and ran == 0:
                # The wrapper claimed this job atomically just before launch;
                # do not leave it stuck in 'running' until the 2h reset.
                _jr = cq.get(c, force_job)
                if _jr and _jr["state"] == "running":
                    cq.set_state(c, force_job, "pending", result="released: load guard tripped after claim")
                    c.commit()
                    log(f"released claim on #{force_job} (load guard)")
            break'''
replace_once(old_guard, new_guard, "load-guard claim release")

assert text != orig
if not BACKUP.exists():
    BACKUP.write_text(orig)
P.write_text(text)
print("patched worker.py; backup at", BACKUP)
