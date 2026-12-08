pass
#!/usr/bin/env python3
"""cq: CIOS dev job queue (SQLite at ~/cios/queue/queue.db).

States: pending, running, review, failed, blocked-needs-bigger-model, done,
        split, research-proposed, ask-Ariel (an M/L/XL parent that has been decomposed into S children;
        it becomes done only when every child is done, i.e. merged).
"""
import argparse, json, os, sqlite3, sys, time, re
from pathlib import Path

HOME = Path.home()
QROOT = Path(os.environ.get("CIOS_QUEUE_ROOT", HOME / "cios/queue"))
DB = QROOT / "queue.db"
STATES = ["pending", "running", "review", "failed", "blocked-needs-bigger-model", "done", "split", "research-proposed", "ask-Ariel", "needs-review"]
SIZES = ["S", "M", "L", "XL"]
TIERS = {"tiny": 0, "mid": 1, "large": 2}

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(
  id INTEGER PRIMARY KEY, parent_id INTEGER, seq INTEGER DEFAULT 0,
  milestone TEXT, morder INTEGER DEFAULT 0, title TEXT, slug TEXT,
  size TEXT, min_model TEXT, kind TEXT, state TEXT DEFAULT 'pending',
  deps TEXT DEFAULT '[]', spec TEXT DEFAULT '{}', paused INTEGER DEFAULT 0,
  attempts INTEGER DEFAULT 0, next_try_at REAL DEFAULT 0,
  branch TEXT, pr_url TEXT, pr_number INTEGER, log_dir TEXT, result TEXT,
  created_at REAL, updated_at REAL);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, job_id INTEGER, ts REAL, msg TEXT);
CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
"""


def db():
    QROOT.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    return c


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "job"


def now():
    return time.time()


def event(c, jid, msg):
    c.execute("INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)", (jid, now(), msg))


def add_job(c, title, size="S", min_model="tiny", kind="doc", milestone="M0", morder=0,
            parent_id=None, seq=0, deps=None, spec=None, state="pending"):
    assert size in SIZES and min_model in TIERS
    t = now()
    cur = c.execute(
        "INSERT INTO jobs(parent_id,seq,milestone,morder,title,slug,size,min_model,kind,state,deps,spec,created_at,updated_at)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (parent_id, seq, milestone, morder, title, slugify(title), size, min_model, kind, state,
         json.dumps(deps or []), json.dumps(spec or {}), t, t))
    event(c, cur.lastrowid, f"created state={state}")
    return cur.lastrowid


def set_state(c, jid, state, **kw):
    assert state in STATES
    sets = ["state=?", "updated_at=?"]; vals = [state, now()]
    for k, v in kw.items():
        sets.append(f"{k}=?"); vals.append(v)
    vals.append(jid)
    c.execute(f"UPDATE jobs SET {','.join(sets)} WHERE id=?", vals)
    event(c, jid, f"state={state} " + " ".join(f"{k}={v}" for k, v in kw.items() if k != 'result'))


def get(c, jid):
    return c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()


def children(c, jid):
    return c.execute("SELECT * FROM jobs WHERE parent_id=? ORDER BY seq,id", (jid,)).fetchall()


def deps_done(c, row):
    for d in json.loads(row["deps"] or "[]"):
        r = get(c, d)
        if r is None or r["state"] != "done":
            return False
    return True


IMPL_KINDS = ("code", "test")
LANDED = ("done", "ready-for-pr")


def rollup(c):
    """A split parent is done only when all its children are done (merged).

    A code parent additionally needs at least one code/test child landed
    (done or ready-for-pr); its children may be done or ready-for-pr. A
    doc-only landing never closes a code parent (b76 verify, 2026-12-05).
    """
    changed = True
    while changed:
        changed = False
        for p in c.execute("SELECT * FROM jobs WHERE state='split'").fetchall():
            ch = children(c, p["id"])
            if not ch:
                continue
            if p["kind"] == "code":
                if not all(x["state"] in LANDED for x in ch):
                    continue
                if not any(x["kind"] in IMPL_KINDS and x["state"] in LANDED for x in ch):
                    continue
                set_state(c, p["id"], "done", result="all children landed incl. implementation"); changed = True
            elif all(x["state"] == "done" for x in ch):
                set_state(c, p["id"], "done", result="all children merged"); changed = True


def meta_get(c, k, d=None):
    r = c.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
    return r["v"] if r else d


def meta_set(c, k, v):
    c.execute("INSERT INTO meta(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)))


def export_snapshot(c, path, tier):
    """TSV for the Skynet driver: one job per line, deps already resolved."""
    t = now()
    lines = ["# id\tparent\tsize\tmin_model\tkind\tstate\tready\tnchildren\tmorder\tseq\ttitle"]
    for r in c.execute("SELECT * FROM jobs ORDER BY morder,COALESCE(parent_id,id),parent_id IS NOT NULL,seq,id"):
        ready = int(r["state"] == "pending" and not r["paused"] and r["next_try_at"] <= t and deps_done(c, r))
        nch = c.execute("SELECT COUNT(*) FROM jobs WHERE parent_id=?", (r["id"],)).fetchone()[0]
        lines.append("\t".join(str(x) for x in [r["id"], r["parent_id"] or 0, r["size"], r["min_model"], r["kind"],
                                                r["state"], ready, nch, r["morder"], r["seq"],
                                                r["title"].replace("\t", " ")]))
    Path(path).write_text("\n".join(lines) + "\n")


def export_units(c, path):
    """Decomposition units of undecomposed M/L/XL parents, for the Skynet driver."""
    lines = ["# parent\tunit_type\tname\ttarget\thard"]
    for r in c.execute("SELECT * FROM jobs WHERE size!='S' AND state='pending'"):
        if c.execute("SELECT COUNT(*) FROM jobs WHERE parent_id=?", (r["id"],)).fetchone()[0]:
            continue
        for u in json.loads(r["spec"]).get("units", []):
            lines.append("\t".join([str(r["id"]), u["type"], u["name"].replace("\t", " "),
                                    u.get("target", ""), "1" if u.get("hard") else "0"]))
    Path(path).write_text("\n".join(lines) + "\n")


def apply_children(c, plan_path):
    """Insert CHILD lines written by the Skynet decomposer; mark parents split."""
    by_parent = {}
    for line in Path(plan_path).read_text().splitlines():
        p = line.split("\t")
        if p[0] != "CHILD" or len(p) < 9:
            continue
        _, parent, seq, kind, min_model, dep_prev, target, uname, title = p[:9]
        by_parent.setdefault(int(parent), []).append((int(seq), kind, min_model, dep_prev == "1", target, uname, title))
    made = 0
    for pid, kids in by_parent.items():
        par = get(c, pid)
        if par is None or children(c, pid):
            continue
        pspec = json.loads(par["spec"] or "{}"); pdeps = json.loads(par["deps"] or "[]")
        prev = None
        made_ids = []  # (real job id, kind) of every inserted child
        for seq, kind, mm, dep_prev, target, uname, title in sorted(kids):
            unit = next((u for u in pspec.get("units", []) if u["name"] == uname), {})
            spec = {"target": target, "unit": uname, "context": unit.get("context", pspec.get("context", [])),
                    "detail": unit.get("detail", ""), "parent_goal": par["title"]}
            deps = list(pdeps) if kind != "doc" else []
            if dep_prev and prev:
                deps.append(prev)
            prev = add_job(c, title, "S", mm, kind, par["milestone"], par["morder"], pid, seq, deps, spec)
            made_ids.append((prev, kind))
            made += 1
        n_kids = len(kids)
        if par["kind"] == "code" and not any(k in IMPL_KINDS for _, k in made_ids):
            # Design-only decomposition of a code parent: add the implementation
            # child after the emitted kids so it can depend on their real ids.
            mm = par["min_model"] if par["min_model"] in TIERS else "tiny"
            seq = max(k[0] for k in kids) + 1
            design_ids = [jid for jid, _ in made_ids]
            spec = {"target": pspec.get("target", ""), "unit": "implementation",
                    "context": pspec.get("context", []), "parent_goal": par["title"],
                    "detail": (f"Implement the parent goal: {par['title']}. {pspec.get('detail', '')} "
                               "Acceptance: real logic in the target (no stubs, comment-only or "
                               "scaffolding diffs), tests that fail without the change, host gate + CI green.").strip()}
            add_job(c, "Implement: " + par["title"], "S", mm, "code", par["milestone"], par["morder"],
                    pid, seq, list(pdeps) + design_ids, spec)
            made += 1
            n_kids += 1
        set_state(c, pid, "split", result=f"decomposed into {n_kids} S jobs")
    return made


def unblock_for_tier(c, tier):
    n = 0
    for r in c.execute("SELECT * FROM jobs WHERE state='blocked-needs-bigger-model'").fetchall():
        if TIERS[r["min_model"]] <= TIERS[tier]:
            set_state(c, r["id"], "pending", result="model tier now sufficient"); n += 1
    return n


# ---------------- CLI ----------------
def fmt(r):
    p = f" ^{r['parent_id']}" if r["parent_id"] else ""
    pz = " [paused]" if r["paused"] else ""
    return f"#{r['id']:<4} {r['state']:<27} {r['size']:<2} {r['min_model']:<5} {r['milestone']:<4} {r['kind']:<12}{p:<6} {r['title']}{pz}"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cq", description="CIOS dev job queue")
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("add", help="add a job")
    a.add_argument("title"); a.add_argument("--size", default="S", choices=SIZES)
    a.add_argument("--model", default="tiny", choices=list(TIERS)); a.add_argument("--kind", default="doc")
    a.add_argument("--milestone", default="M0"); a.add_argument("--target", default="")
    a.add_argument("--detail", default=""); a.add_argument("--after", type=int, action="append", default=[])
    l = sp.add_parser("list", help="list jobs")
    l.add_argument("--state"); l.add_argument("--size"); l.add_argument("--milestone"); l.add_argument("--all", action="store_true")
    l.add_argument("--top", action="store_true", help="only top-level (parents and standalone S jobs)")
    s = sp.add_parser("show", help="show one job, its children and log"); s.add_argument("id", type=int)
    r = sp.add_parser("retry", help="put a failed/review/blocked job back to pending"); r.add_argument("id", type=int)
    p = sp.add_parser("pause", help="pause a job, or the whole queue with no id"); p.add_argument("id", type=int, nargs="?")
    u = sp.add_parser("resume", help="resume a job, or the whole queue"); u.add_argument("id", type=int, nargs="?")
    sp.add_parser("counts", help="counts by size and state")
    sp.add_parser("status", help="queue status summary")
    d = sp.add_parser("done", help="mark a job done by hand (e.g. after you merge a review PR)"); d.add_argument("id", type=int)
    sp.add_parser("next", help="show what the worker would try next")
    args = ap.parse_args(argv)
    c = db()
    with c:
        if args.cmd == "add":
            spec = {"target": args.target, "detail": args.detail}
            if args.size != "S":
                spec["units"] = [{"type": "doc", "name": "design", "target": args.target or "docs/os/" + slugify(args.title) + ".md"}]
            jid = add_job(c, args.title, args.size, args.model, args.kind, args.milestone, 999, None, 0, args.after, spec)
            print(f"added #{jid}" + (" (will be split into S jobs before it runs)" if args.size != "S" else ""))
        elif args.cmd == "list":
            q = "SELECT * FROM jobs WHERE 1=1"; v = []
            if args.state: q += " AND state=?"; v.append(args.state)
            if args.size: q += " AND size=?"; v.append(args.size)
            if args.milestone: q += " AND milestone=?"; v.append(args.milestone)
            if args.top: q += " AND parent_id IS NULL"
            elif not (args.all or args.state or args.size or args.milestone):
                q += " AND state NOT IN ('done')"
            q += " ORDER BY morder,COALESCE(parent_id,id),parent_id IS NOT NULL,seq,id"
            for row in c.execute(q, v):
                print(fmt(row))
        elif args.cmd == "show":
            row = get(c, args.id)
            if not row: sys.exit(f"no job #{args.id}")
            for k in row.keys():
                if row[k] not in (None, "", "[]", "{}"):
                    val = row[k]
                    if k in ("created_at", "updated_at", "next_try_at") and val:
                        val = time.strftime("%Y-%m-%d %H:%M %Z", time.localtime(val))
                    print(f"{k:>12}: {val}")
            for ch in children(c, args.id):
                print("   child " + fmt(ch))
            for e in c.execute("SELECT * FROM events WHERE job_id=? ORDER BY id DESC LIMIT 15", (args.id,)):
                print(time.strftime("  %m-%d %H:%M ", time.localtime(e["ts"])) + e["msg"][:200])
        elif args.cmd == "retry":
            set_state(c, args.id, "pending", attempts=0, next_try_at=0); print(f"#{args.id} -> pending")
        elif args.cmd in ("pause", "resume"):
            val = 1 if args.cmd == "pause" else 0
            if args.id is None:
                meta_set(c, "paused", val); print("queue " + ("paused" if val else "resumed"))
            else:
                c.execute("UPDATE jobs SET paused=? WHERE id=? OR parent_id=?", (val, args.id, args.id))
                event(c, args.id, args.cmd); print(f"#{args.id} {args.cmd}d (with its children)")
        elif args.cmd == "done":
            set_state(c, args.id, "done", result="marked done by hand"); rollup(c); print(f"#{args.id} -> done")
        elif args.cmd in ("counts", "status"):
            print("size  " + "".join(f"{s[:12]:>13}" for s in STATES) + "    total")
            for z in SIZES:
                row = [c.execute("SELECT COUNT(*) FROM jobs WHERE size=? AND state=?", (z, s)).fetchone()[0] for s in STATES]
                print(f"{z:<5} " + "".join(f"{n:>13}" for n in row) + f"{sum(row):>9}")
            tot = c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            print(f"total jobs: {tot}; queue paused: {meta_get(c, 'paused', '0') == '1'}; fail streak: {meta_get(c, 'fail_streak', '0')}")
            if args.cmd == "status":
                print("last cycle:", meta_get(c, "last_cycle", "never"))
        elif args.cmd == "next":
            t = now()
            for row in c.execute("SELECT * FROM jobs WHERE state='pending' AND size='S' AND paused=0 ORDER BY morder,COALESCE(parent_id,id),seq,id"):
                if row["next_try_at"] <= t and deps_done(c, row):
                    print(fmt(row)); break
            else:
                print("nothing ready")


if __name__ == "__main__":
    main()
