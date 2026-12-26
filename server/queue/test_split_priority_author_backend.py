#!/usr/bin/env python3
"""Item8 tests (2026-12-26): splitter priority inheritance at birth +
worker per-job author_backend attribution (#17299). Temp DB/state only."""
import json, sqlite3, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, "/root/cios/queue")
import cq
import worker

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name, extra)
    if not cond:
        fails.append(name)

TMP = Path(tempfile.mkdtemp(prefix="item8-"))
c = sqlite3.connect(TMP / "q.db"); c.row_factory = sqlite3.Row
c.executescript(cq.SCHEMA)

def split(parent_id, kids):
    plan = TMP / f"plan-{parent_id}.tsv"
    plan.write_text("".join(
        f"CHILD\t{parent_id}\t{seq}\t{kind}\ttiny\t{dep}\tdocs/x.md\t{unit}\t{title}\n"
        for seq, kind, dep, unit, title in kids))
    return cq.apply_children(c, plan)

# --- (a) priority=1 L parent -> all S children priority=1, morder kept.
# Non-forex/security title + morder=-7 so floors cannot mask inheritance.
spec = {"target": "docs/x.md", "detail": "d",
        "units": [{"type": "doc", "name": "u1", "target": "docs/x.md"},
                  {"type": "doc", "name": "u2", "target": "docs/x.md"}]}
pid = cq.add_job(c, "ITEM8 widget redesign", "L", "mid", "code", "M0", -7,
                 None, 0, [], spec, priority=1)
c.commit()
made = split(pid, [(1, "doc", "0", "u1", "ITEM8 design part one"),
                   (2, "doc", "1", "u2", "ITEM8 design part two")])
c.commit()
kids = cq.children(c, pid)
check("split made 2 kids + Implement child", made == 3 and len(kids) == 3,
      f"made={made} kids={[k['id'] for k in kids]}")
check("children priority=1 at birth",
      all(k["priority"] == 1 for k in kids),
      str([(k["id"], k["priority"]) for k in kids]))
check("children morder inherited -7",
      all(k["morder"] == -7 for k in kids),
      str([(k["id"], k["morder"]) for k in kids]))
check("parent split", cq.get(c, pid)["state"] == "split")

# --- (a) p0 parent -> p0 children (no false flagging)
pid0 = cq.add_job(c, "ITEM8 plain cleanup", "M", "tiny", "doc", "M0", 5,
                  None, 0, [], {"units": [{"type": "doc", "name": "u1",
                                           "target": "docs/x.md"}]})
c.commit()
split(pid0, [(1, "doc", "0", "u1", "ITEM8 plain part")]); c.commit()
k0 = cq.children(c, pid0)
check("p0 parent children stay p0/morder5",
      k0 and all(k["priority"] == 0 and k["morder"] == 5 for k in k0),
      str([(k["priority"], k["morder"]) for k in k0]))

# --- (a) add_job child path itself inherits (auto-debug split / follow-up)
cid = cq.add_job(c, "ITEM8 followup slice", "S", "tiny", "code", "M0", -7,
                 pid, 9, [], {"target": "docs/x.md"})
c.commit()
check("add_job child of p1 parent born p1",
      cq.get(c, cid)["priority"] == 1, str(cq.get(c, cid)["priority"]))

# --- (b) two parallel jobs, different backends, global naming a third:
# each records its own author_backend (the #17299 acceptance).
home = TMP / "home"; state = home / "cios/state"; state.mkdir(parents=True)
now = time.time()
(state / "model-last.json").write_text(json.dumps(
    {"backend": "global-racer", "ts_epoch": now}))
jobs = {}
for jid, backend in ((9101, "groq"), (9102, "openrouter")):
    (state / f"model-last-job-{jid}.json").write_text(json.dumps(
        {"backend": backend, "ts_epoch": now}))
    real = cq.add_job(c, f"ITEM8 author probe {jid}", "S", "tiny", "code",
                      "M0", 999, None, 0, [], {"target": "docs/x.md"})
    c.commit()
    job = cq.get(c, real); job["id"] = real
    # per-job file is keyed by real id in production; mirror that here
    (state / f"model-last-job-{real}.json").write_text(json.dumps(
        {"backend": backend, "ts_epoch": now}))
    used = worker.used_backend(job, home=home, now_ts=now)
    check(f"used_backend #{real} = {backend} not global",
          used == backend, used)
    check(f"record_author_backend #{real}",
          worker.record_author_backend(c, job, used) is True)
    stored = json.loads(cq.get(c, real)["spec"])
    check(f"spec author_backend #{real} = {backend}",
          stored.get("author_backend") == backend, str(stored.get("author_backend")))
    jobs[real] = backend

# --- (b) fallback rules: no per-job file + fresh global -> global;
# stale global -> "" (never credit a stale racer).
check("fresh global fallback",
      worker.used_backend({"id": 424242}, home=home, now_ts=now) == "global-racer")
check("stale global refused",
      worker.used_backend({"id": 424242}, home=home, now_ts=now + 1801) == "")
check("record_author_backend empty is no-op",
      worker.record_author_backend(c, {"id": 1, "spec": "{}"}, "") is False)

print("FAILURES:", fails or "none")
sys.exit(1 if fails else 0)
