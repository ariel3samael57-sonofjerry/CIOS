#!/usr/bin/env python3
"""cq: CIOS dev job queue (SQLite at ~/cios/queue/queue.db).

States: pending, running, review, ready-for-pr, failed, blocked-needs-bigger-model, done,
        split, research-proposed, ask-Ariel (an M/L/XL parent that has been decomposed into S children;
        it becomes done only when every child is done, i.e. merged),
        retired, superseded (terminal, NOT landed: `cq retire <id> --reason ...` /
        `cq supersede <id> --by <keeper-id>`; excluded from done/landed counts).
"""
import argparse, json, os, sqlite3, sys, time, re
from pathlib import Path

HOME = Path.home()
QROOT = Path(os.environ.get("CIOS_QUEUE_ROOT", HOME / "cios/queue"))
DB = QROOT / "queue.db"
STATES = ["pending", "running", "review", "ready-for-pr", "failed", "blocked-needs-bigger-model", "done", "split", "research-proposed", "ask-Ariel", "needs-review", "merged-unproven", "retired", "superseded"]
KNOWN_STATES = set(STATES)
# Terminal non-landed states (2026-12-26): a retired/superseded job was
# duplicate / superseded / already-existing / garbage -- it must never
# count as done/landed anywhere, never be claimed, and never be
# resurrected by retry/done/set_state. Only retire_job() enters them.
RETIRED_STATES = ("retired", "superseded")
SIZES = ["S", "M", "L", "XL"]
TIERS = {"tiny": 0, "mid": 1, "large": 2}

# --- claim-order floors (2026-12-26, C1): ONE ordering everywhere:
# priority DESC, morder ASC, parent/seq/id. priority=1 must never sort
# last behind morder=999 (408 p1 pending, first p1 claim rank 1480/1990).
# Forex floor morder<=-15, security floor morder<=-10 (Adam 2026-12-03).
FOREX_RE = re.compile(r"forex|oanda|\bscalp\b", re.I)
SECURITY_RE = re.compile(r"security|\botan\b|bughunt|sshd|dnsmasq|cve-\d", re.I)
CLAIM_ORDER = "priority DESC, morder ASC, COALESCE(parent_id,id), seq, id"

def floor_morder(title, kind="", spec=None):
    """-15 forex, -10 security, else None. Title/kind/spec-target scan."""
    blob = " ".join([str(title or ""), str(kind or "")])
    if isinstance(spec, dict):
        blob += " " + str(spec.get("target") or "") + " " + str(spec.get("milestone") or "")
    if FOREX_RE.search(blob):
        return -15
    if SECURITY_RE.search(blob):
        return -10
    return None

# --- failure-cause classification (2026-12-26): format/spec failures must
# never tier-escalate; a bigger model emitting the same patch fails identically.
_FORMAT_RE = re.compile(
    r"diff does not apply|no valid patches|only garbage|junk-patch|no unified diff|"
    r"reply has no unified diff|already exists|section already present|unsafe .*path|"
    r"no safe changed paths|no changes|files changed|diff \d+ lines|doc target|"
    r"mentions a file that does not exist|no '## ' heading|code fences|"
    r"which already exists|create.*existing", re.I)
_CAPABILITY_RE = re.compile(
    r"host gate failed|identical answer|correct vectors|repetitive output|"
    r"needs a bigger model|test.*fail|assertion", re.I)

def classify_failure(err):
    """'format' (patch/spec shape: same-tier repair) vs 'capability' (may escalate)."""
    t = str(err or "")
    if _FORMAT_RE.search(t) and not re.search(r"host gate failed", t, re.I):
        return "format"
    if _CAPABILITY_RE.search(t):
        return "capability"
    return "capability"  # unknown keeps prior behaviour

def blocked_report(c, threshold_hours=6, now_ts=None):
    """Rule 5: blocked jobs older than threshold are decomposition/Muse
    candidates, surfaced instead of silently waiting for a large backend."""
    t = now_ts if now_ts is not None else now()
    out = []
    _cols = {r[1] for r in c.execute("PRAGMA table_info(jobs)")}
    _pri = "priority" if "priority" in _cols else "0 AS priority"
    for r in c.execute(f"SELECT id,title,{_pri},morder,attempts,updated_at,result FROM jobs "
                       "WHERE state='blocked-needs-bigger-model' ORDER BY priority DESC,morder,id"):
        age_h = (t - (r["updated_at"] or t)) / 3600.0
        if age_h >= threshold_hours:
            out.append({"id": r["id"], "title": r["title"], "priority": r["priority"],
                        "morder": r["morder"], "attempts": r["attempts"],
                        "blocked_hours": round(age_h, 1),
                        "flag": "needs-decomposition-or-claude-backend",
                        "result": (r["result"] or "")[:200]})
    return out

def watchdog_metrics(c, now_ts=None):
    """Never-again metrics (2026-12-26). Invariants that must stay 0:
    format_failure_escalations, blocked_zero_attempts. blocked_over_24h is
    the stall alarm. Counters written by worker._cap_decision in meta."""
    t = now_ts if now_ts is not None else now()
    def q(sql, *a):
        try: return c.execute(sql, a).fetchone()[0]
        except Exception: return 0
    return {
        "blocked_total": q("SELECT COUNT(*) FROM jobs WHERE state='blocked-needs-bigger-model'"),
        "blocked_over_24h": q("SELECT COUNT(*) FROM jobs WHERE state='blocked-needs-bigger-model' AND updated_at<?", t - 86400),
        "blocked_zero_attempts": q("SELECT COUNT(*) FROM jobs WHERE state='blocked-needs-bigger-model' AND COALESCE(attempts,0)=0"),
        "format_failure_escalations": int(meta_get(c, "wd_format_escalations", "0") or 0),
        "format_repairs": int(meta_get(c, "wd_format_repairs", "0") or 0),
        "split_before_block": int(meta_get(c, "wd_split_before_block", "0") or 0),
        "merged_unproven": q("SELECT COUNT(*) FROM jobs WHERE state='merged-unproven'"),
        "unproven_done_7d": unproven_done_count(c, 7),
        "review_total": q("SELECT COUNT(*) FROM jobs WHERE state IN ('review','needs-review')"),
        "review_sla_breach_48h": q("SELECT COUNT(*) FROM jobs WHERE state IN ('review','needs-review') AND created_at<?", t - 48*3600),
        "done_parents_open_children": q("SELECT COUNT(DISTINCT p.id) FROM jobs p JOIN jobs ch ON ch.parent_id=p.id WHERE p.state='done' AND ch.state NOT IN ('done','retired','superseded')"),
        "retired": q("SELECT COUNT(*) FROM jobs WHERE state='retired'"),
        "superseded": q("SELECT COUNT(*) FROM jobs WHERE state='superseded'"),
    }

def retry_job(c, jid, keep_model=False):
    """Rule 4: retry resets large->mid (re-derive; instant re-block otherwise)
    unless keep_model. Returns (old_model, new_model)."""
    row = get(c, jid)
    if row and row.get("state") in RETIRED_STATES:
        raise ValueError(f"#{jid} is {row['state']} (terminal, not landed); "
                         "queue a new job instead of retrying it")
    old = (row or {}).get("min_model") or "tiny"
    new = old if keep_model or old != "large" else "mid"
    kw = {"attempts": 0, "next_try_at": 0}
    if new != old:
        kw["min_model"] = new
    set_state(c, jid, "pending", **kw)
    try:
        meta_set(c, f"format_repair:{jid}", 0)
    except Exception:
        pass
    return old, new

try:  # perfect-coding gate 1 (pre-queue job-spec diagnostics); fail open if absent
    from spec_gate import SpecRejected
except Exception:  # pragma: no cover
    class SpecRejected(ValueError):
        report = {}

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(
  id INTEGER PRIMARY KEY, parent_id INTEGER, seq INTEGER DEFAULT 0,
  milestone TEXT, morder INTEGER DEFAULT 0, title TEXT, slug TEXT,
  size TEXT, min_model TEXT, kind TEXT, state TEXT DEFAULT 'pending',
  deps TEXT DEFAULT '[]', spec TEXT DEFAULT '{}', paused INTEGER DEFAULT 0,
  attempts INTEGER DEFAULT 0, next_try_at REAL DEFAULT 0,
  branch TEXT, pr_url TEXT, pr_number INTEGER, log_dir TEXT, result TEXT,
  created_at REAL, updated_at REAL, priority INTEGER DEFAULT 0,
  retire_reason TEXT, superseded_by INTEGER);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, job_id INTEGER, ts REAL, msg TEXT);
CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
CREATE INDEX IF NOT EXISTS idx_jobs_claim ON jobs(state, paused, morder, parent_id, seq, id);
CREATE INDEX IF NOT EXISTS idx_jobs_parent ON jobs(parent_id);
CREATE INDEX IF NOT EXISTS idx_events_job_ts ON events(job_id, ts);
"""



def as_dict(row):
    """Plain dict from a sqlite3.Row (or mapping). None stays None.

    sqlite3.Row has no .get() on Python 3.14, and ``"col" in row`` is False
    even when the column exists, so callers must not treat rows as dicts.
    """
    if row is None:
        return None
    if isinstance(row, dict):
        return row
    return {k: row[k] for k in row.keys()}


def row_get(row, key, default=None):
    """dict.get() for a sqlite3.Row or mapping."""
    if row is None:
        return default
    if isinstance(row, dict):
        return row.get(key, default)
    try:
        keys = row.keys() if hasattr(row, "keys") else ()
        if key in keys:
            return row[key]
    except (KeyError, IndexError, TypeError):
        pass
    return default


def clear_fail_streak(c):
    """Reset the failure streak and lift global backoff."""
    meta_set(c, "fail_streak", 0)
    meta_set(c, "next_cycle_at", 0)


def db():
    QROOT.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=30)
    # Lock-contention hardening (2026-12-01): WAL is set on the DB;
    # explicit busy_timeout + synchronous=NORMAL (WAL-safe, shorter
    # write-lock holds) on every queue connection.
    c.execute("PRAGMA busy_timeout=30000")
    c.execute("PRAGMA synchronous=NORMAL")
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    _migrate(c)
    return c


def _migrate(c):
    """Add retire_reason/superseded_by to pre-2026-12-26 DBs. Idempotent;
    a concurrent connection winning the ALTER race is not an error."""
    cols = {r[1] for r in c.execute("PRAGMA table_info(jobs)")}
    for col, ddl in (("retire_reason", "ALTER TABLE jobs ADD COLUMN retire_reason TEXT"),
                     ("superseded_by", "ALTER TABLE jobs ADD COLUMN superseded_by INTEGER")):
        if col not in cols:
            try:
                c.execute(ddl)
            except sqlite3.OperationalError as e:
                if "duplicate column" not in str(e).lower():
                    raise


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "job"


def now():
    return time.time()


def event(c, jid, msg):
    _write(c, "INSERT INTO events(job_id,ts,msg) VALUES(?,?,?)", (jid, now(), msg))

def _is_locked(exc):
    m = str(exc).lower()
    return "locked" in m or "busy" in m


def _write(c, sql, vals=()):
    """Execute one write statement with bounded retry on lock contention.

    WAL allows a single writer; with ~24 lanes claiming plus workers
    landing, a write can still hit SQLITE_BUSY past busy_timeout when
    slow claim transactions queue ahead of it (2026-12-11 stall: 74
    min without a landing, workers dying in clear_fail_streak).
    Retrying the single statement is safe: a BUSY write applied
    nothing and any surrounding transaction stays open. Bounded:
    ~20s worst case, then raise."""
    delay = 0.25
    for attempt in range(9):
        try:
            return c.execute(sql, vals)
        except sqlite3.OperationalError as e:
            if not _is_locked(e) or attempt == 8:
                raise
            time.sleep(delay + (attempt % 3) * 0.05)
            delay = min(delay * 2, 4.0)



def add_job(c, title, size="S", min_model="tiny", kind="doc", milestone="M0", morder=0,
            parent_id=None, seq=0, deps=None, spec=None, state="pending", gate=None,
            priority=0):
    # Insert validation (2026-12-11): a raw insert with NULL title / state=runnable
    # (job #9722) crashed export_snapshot every dev mesh cycle. Reject malformed
    # rows here so they can never enter through the supported path.
    if not isinstance(title, str) or not title.strip():
        raise ValueError(f"add_job: title must be a non-empty string, got {title!r}")
    if state not in KNOWN_STATES:
        raise ValueError(f"add_job: unknown state {state!r}; valid: {sorted(KNOWN_STATES)}")
    if not isinstance(kind, str) or not kind.strip():
        raise ValueError(f"add_job: kind must be a non-empty string, got {kind!r}")
    # Perfect-coding gate 1 (Adam, Dec 8 2026): diagnose + fix the spec BEFORE it is queued.
    # strict (cq add / planners) raises SpecRejected with a report; default mode corrects in
    # place and records unresolved findings. CIOS_SPEC_GATE=off disables. Fails open on gate bugs.
    _gate_rep = None
    try:
        import spec_gate as _sg
    except Exception:
        _sg = None
    if _sg is not None:
        size, min_model, kind, spec, _gate_rep = _sg.diagnose_for_add(c, title, size, min_model, kind, spec, gate=gate)
    assert size in SIZES and min_model in TIERS
    # STANDARDS item 2 (Dec 6 flip readiness): jobs are born with
    # REQ:/PARENT:/TEST: stamps derived from their metadata.
    try:
        import traceability_backfill as _tb
        _jobd = {"title": title, "kind": kind, "milestone": milestone,
                 "parent_id": parent_id, "spec": json.dumps(spec or {})}
        _spec_json, _ = _tb.stamp_spec(_jobd, retroactive=False)
        spec = json.loads(_spec_json)
    except Exception:
        pass  # stamping must never block job creation; landing hook backstops
    # Forex/security floor at birth (2026-12-26): new forex jobs get
    # morder<=-15 AND priority>=1 automatically; security morder<=-10.
    _floor = floor_morder(title, kind, spec)
    if _floor is not None:
        morder = min(int(morder or 0), _floor)
        if _floor == -15:
            priority = max(int(priority or 0), 1)
    # Priority inheritance at birth (2026-12-26 item8): splitter children
    # inherited morder but not the priority flag, leaving watchdog R4 to
    # reflag after the fact. Inherit here so every child-creation path
    # (apply_children, worker auto-debug split, follow-ups) is born right.
    if parent_id:
        try:
            _par = c.execute("SELECT priority FROM jobs WHERE id=?",
                             (parent_id,)).fetchone()
            if _par is not None:
                priority = max(int(priority or 0),
                               int(row_get(_par, "priority", 0) or 0))
        except Exception:
            pass  # pre-priority-column DB; morder floor still applies
    t = now()
    cur = _write(c,
        "INSERT INTO jobs(parent_id,seq,milestone,morder,title,slug,size,min_model,kind,state,deps,spec,created_at,updated_at)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (parent_id, seq, milestone, morder, title, slugify(title), size, min_model, kind, state,
         json.dumps(deps or []), json.dumps(spec or {}), t, t))
    if int(priority or 0) > 0:
        try:
            _write(c, "UPDATE jobs SET priority=? WHERE id=?",
                   (int(priority), cur.lastrowid))
        except Exception:
            pass  # pre-priority-column DB; morder floor still applies
    event(c, cur.lastrowid, f"created state={state}")
    if _gate_rep:
        for _x in _gate_rep.get("corrections", []):
            event(c, cur.lastrowid, "gate1 fixed in place: " + _x)
        for _x in _gate_rep.get("errors", []):
            event(c, cur.lastrowid, "gate1 UNRESOLVED: " + _x)
    # Recurrence breaker (2026-12-26): >=2 same-cause repairs/72h blocks
    # the 3rd same-route repair (paused, flagged decompose/different-route).
    try:
        _rc = recurrence_count(c, title, spec) - 1  # exclude self
        if _rc >= 2:
            _write(c, "UPDATE jobs SET paused=1 WHERE id=?", (cur.lastrowid,))
            event(c, cur.lastrowid,
                  f"recurrence-breaker: {_rc} same-cause repairs in 72h; "
                  "paused - decompose or take a different route, do not re-run same repair")
    except Exception:
        pass
    return cur.lastrowid


# --- DONE-PROOF gate (2026-12-26, C4; generalizes OTAN proof gate) ---
# Merge alone is not done for ops/security/code. Forward-only: existing
# done rows grandfathered. Unproven merges land in merged-unproven
# (deps unlock, parent rollup does NOT close) until proof/waiver recorded
# via: cq.py done <id> --proof "<live evidence>" | --waiver "<reason>".
PROOF_KINDS = {"code", "test", "toolchain", "build", "port", "smart-contract", "kbot-selfdev"}
_LIVE_PROOF_RE = re.compile(
    r"proof:|waiver:|live[- ]proof|verified live|sha256|systemctl|deploy(ed)?\b|"
    r"timer.*(success|passed|exit 0)|exit 0|live file|hash[- ]match", re.I)
_CI_PROOF_RE = re.compile(
    r"proof:|waiver:|ci [^;]*=success|tests? (pass|passed|green)|pytest|"
    r"host gate|rc=0|exit 0|verified|sha256", re.I)

def proof_required(row):
    kind = (row_get(row, "kind") or "").lower()
    title = row_get(row, "title") or ""
    if kind == "ops" or re.search(r"\bSEC-|security|\botan\b", title, re.I):
        return "live"
    if kind in PROOF_KINDS:
        return "ci"
    return None

def has_proof(row, result):
    need = proof_required(row)
    if not need:
        return True
    r = str(result or "")
    if r.startswith("all children done"):
        return True
    return bool((_LIVE_PROOF_RE if need == "live" else _CI_PROOF_RE).search(r))

def unproven_done_count(c, days=7):
    """Grandfathered merge-only done (ops/security/code) in window."""
    n = 0
    for r in c.execute("SELECT kind,title,result FROM jobs WHERE state='done' AND updated_at>?",
                       (now() - days * 86400,)):
        if not has_proof(r, r["result"]):
            n += 1
    return n

_REPAIR_RE = re.compile(r"repair|requeue|fix[- ]?up|retry|false[- ]done|re-?run", re.I)
def recurrence_signature(title, spec):
    tgt = ""
    if isinstance(spec, dict):
        tgt = str(spec.get("target") or "").strip().lower()
    cause = ""
    blob = (str(title or "") + " " + str((spec or {}).get("detail") or "") if isinstance(spec, dict) else str(title or "")).lower()
    for pat in ("diff does not apply", "already exists", "already present",
                "no valid patches", "timeout", "false-done", "stub"):
        if pat in blob:
            cause = pat; break
    return (tgt, cause)

def recurrence_count(c, title, spec, hours=72):
    """Same-target+cause repair jobs created in window (breaker input)."""
    if not _REPAIR_RE.search(str(title or "")):
        return 0
    tgt, cause = recurrence_signature(title, spec)
    if not tgt and not cause:
        return 0
    n = 0
    for r in c.execute("SELECT title,spec FROM jobs WHERE created_at>?",
                       (now() - hours * 3600,)):
        if not _REPAIR_RE.search(r["title"] or ""):
            continue
        try:
            sp = json.loads(r["spec"] or "{}")
        except Exception:
            sp = {}
        if recurrence_signature(r["title"], sp) == (tgt, cause):
            n += 1
    return n


def set_state(c, jid, state, **kw):
    assert state in STATES
    if state in RETIRED_STATES:
        raise ValueError("retired/superseded are entered only via retire_job() "
                         "(cq retire / cq supersede), never set_state")
    _cur = get(c, jid)
    if _cur and _cur.get("state") in RETIRED_STATES:
        raise ValueError(f"#{jid} is {_cur['state']} (terminal, not landed); "
                         f"refusing set_state -> {state}")
    if state == "done":
        _row = get(c, jid)
        _res = kw.get("result", (_row or {}).get("result"))
        if _row and not has_proof(_row, _res):
            state = "merged-unproven"
            kw["result"] = (str(_res or "merged") +
                " [merged-unproven: no live-proof evidence recorded; "
                "close with cq.py done %d --proof '<evidence>' or --waiver '<reason>']" % jid)
    sets = ["state=?", "updated_at=?"]; vals = [state, now()]
    for k, v in kw.items():
        sets.append(f"{k}=?"); vals.append(v)
    vals.append(jid)
    _write(c, f"UPDATE jobs SET {','.join(sets)} WHERE id=?", vals)
    event(c, jid, f"state={state} " + " ".join(f"{k}={v}" for k, v in kw.items() if k != 'result'))
    if state in ("done", "review", "ready-for-pr", "merged-unproven"):
        # Every landing resets the global fail streak, not just worker
        # run_one: Colab ingest and PR-merge flips pass through set_state
        # too. (2026-12-05: 3 persist fails set a 2h global backoff that
        # could not clear because only run_one cleared the streak, while
        # merges + ingest landed 150+ jobs in the same window.)
        clear_fail_streak(c)
    return state


def get(c, jid):
    return as_dict(c.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone())


def release_claim(c, jid, delay_sec, result, bump_attempts=False):
    """Release a claimed (running) or picked (pending) job back to pending
    WITH a next_try_at backoff, so the next lane cannot instantly reclaim
    it and loop claim->release (claim churn, 2026-12-05: 219 claims for
    35 jobs in 2h). Returns the new next_try_at epoch float."""
    nxt = now() + float(delay_sec)
    kw = {"result": result, "next_try_at": nxt}
    if bump_attempts:
        row = get(c, jid)
        kw["attempts"] = int((row or {}).get("attempts") or 0) + 1
    set_state(c, jid, "pending", **kw)
    return nxt


def children(c, jid):
    return [as_dict(r) for r in c.execute("SELECT * FROM jobs WHERE parent_id=? ORDER BY seq,id", (jid,)).fetchall()]


# Hard safety rules (NOT approval gates): a row tagged ask-Ariel that would
# touch any of these stays held. Paper/testnet only; no mainnet, keys,
# wallets, real money/faucet funding, live trading; Reptilian 1.2/1.6.2
# imports stay paused.
SAFETY_HOLD_RE = re.compile(
    r"mainnet|real (?:funds|money)|private.?key|mnemonic|seed.?phrase|keystore|wallet|faucet|"
    r"start-live|live.?trading|live.?order|LIVE_TRADING|EXECUTE_ORDERS|\.env\b|credential|"
    r"reptilian\s*1\.(?:2|6)", re.I)


def is_ask_ariel(row) -> bool:
    """Human-approval gate removed 2026-11-23 (Adam): ask-Ariel jobs now run and
    report. Only a tagged job whose work would break a hard safety rule stays
    held; docs/research never touch funds or keys, so they always run."""
    title = row["title"] or ""
    try:
        spec = json.loads(row["spec"] or "{}") or {}
    except Exception:
        spec = {}
    tagged = "[ask-Ariel]" in title or row["state"] == "ask-Ariel" or spec.get("tag") == "ask-Ariel"
    if not tagged:
        return False
    if (row["kind"] or "") in ("doc", "research"):
        return False
    blob = title.replace("[ask-Ariel]", "") + " " + str(spec.get("detail") or "")
    return bool(SAFETY_HOLD_RE.search(blob))


# States where a dep will not become 'done' on its own — the queue treats
# these as "stuck". A dependent blocked only by stuck deps may run when the
# queue would otherwise idle (see worker.ready_jobs skip_stuck).
# Adam's rule 2026-11-25: if the queue is stuck, move onto other jobs.
STUCK_DEP_STATES = ("failed", "needs-review", "blocked-needs-bigger-model")


def deps_done(c, row, skip_stuck=False):
    # A dep counts as satisfied when its work is complete: 'done', or
    # 'ready-for-pr' (work done, PR held until the Dec 1 merge window).
    # Adam approved 2026-11-25: ready-for-pr unlocks dependents.
    # With skip_stuck, a dep in a stuck state also counts as satisfied, so
    # the dependent can run instead of waiting forever behind a stuck job.
    for d in json.loads(row["deps"] or "[]"):
        r = get(c, d)
        if r is None:
            return False
        if r["state"] in ("done", "ready-for-pr", "merged-unproven", "retired"):
            continue
        if r["state"] == "superseded":
            # Satisfied only when the keeper's work is in (or there is no
            # keeper recorded, legacy rows). Dependents are normally
            # repointed to the keeper at supersede time; this covers deps
            # created afterwards.
            keeper = row_get(r, "superseded_by")
            if not keeper:
                continue
            k = get(c, keeper)
            if k and k["state"] in ("done", "ready-for-pr", "merged-unproven",
                                    "retired", "superseded"):
                continue
            return False
        if skip_stuck and r["state"] in STUCK_DEP_STATES:
            # A stuck-state dep with a future next_try_at is a deliberate
            # park/gate (e.g. Borg gate 1878), not a stuck failure: never
            # skip it. Only genuinely stuck deps (no future retry) skip.
            nxt = r["next_try_at"]
            if nxt is not None and nxt > now():
                return False
            continue
        return False
    return True


IMPL_KINDS = ("code", "test")
LANDED = ("done",)  # proof-gated: ready-for-pr/merged-unproven never close a parent


def rollup(c):
    """A split parent is done only when all its children are done
    (proof-gated; ready-for-pr/merged-unproven children keep it split).

    A code parent additionally needs at least one code/test child landed;
    a doc-only landing never closes a code parent (b76 verify 2026-12-05;
    #2769 recurrence 2026-12-06). Live-applied from repo job #2504.
    """
    changed = True
    while changed:
        changed = False
        for p in c.execute("SELECT * FROM jobs WHERE state='split'").fetchall():
            ch = children(c, p["id"])
            if not ch:
                continue
            if not all(x["state"] in LANDED + RETIRED_STATES for x in ch):
                continue
            if not any(x["state"] in LANDED for x in ch):
                # Every child retired/superseded: the parent did no landed
                # work either -- retire it, never count it done.
                retire_job(c, p["id"],
                           "all children retired/superseded (rollup)")
                changed = True
                continue
            if p["kind"] == "code" and not any(
                    x["kind"] in IMPL_KINDS and x["state"] in LANDED for x in ch):
                continue
            set_state(c, p["id"], "done", result="all children done (proof-gated rollup)"); changed = True


def retire_job(c, jid, reason, superseded_by=None):
    """Terminal non-landed transition (2026-12-26).

    state='retired', or 'superseded' when superseded_by names the keeper
    job that carries the work. Records retire_reason + superseded_by,
    clears paused, and repoints dependents' deps from jid to the keeper
    (supersede only; a plain retire satisfies deps as-is). Refuses a
    running job (a lane owns it) and a missing/retired keeper. Correcting
    a false 'done' is allowed: done -> retired removes it from every
    done/landed count. Idempotent: re-retiring with the same outcome is
    a no-op returning the current state. Returns the resulting state.
    Caller owns the transaction (commit/rollback)."""
    reason = str(reason or "").strip()
    if not reason:
        raise ValueError("retire/supersede requires a non-empty --reason")
    row = get(c, jid)
    if row is None:
        raise ValueError(f"no job #{jid}")
    state = "superseded" if superseded_by else "retired"
    if row["state"] in RETIRED_STATES:
        if row["state"] == state and \
                (row_get(row, "superseded_by") or None) == (superseded_by or None):
            return row["state"]  # idempotent no-op, no duplicate event
        if row["state"] == "retired" and state == "superseded":
            pass  # upgrade: keeper identified after plain retirement
        else:
            raise ValueError(f"#{jid} is already {row['state']} "
                             f"(reason: {row_get(row, 'retire_reason')!r}); "
                             "terminal states do not change")
    if row["state"] == "running":
        raise ValueError(f"#{jid} is running; retire it after the lane "
                         "releases it (pause first if it must stop)")
    if superseded_by:
        if int(superseded_by) == int(jid):
            raise ValueError("a job cannot supersede itself")
        keeper = get(c, superseded_by)
        if keeper is None:
            raise ValueError(f"no keeper job #{superseded_by}")
        if keeper["state"] in RETIRED_STATES:
            raise ValueError(f"keeper #{superseded_by} is {keeper['state']}; "
                             "supersede by the job that carries the work")
    result = (f"superseded by #{superseded_by}: {reason}" if superseded_by
              else f"retired: {reason}")
    # Conditional UPDATE on the state we just read: if a lane claimed the
    # job (pending -> running) in between, rowcount is 0 and nothing was
    # retired under the lane.
    cur = _write(c,
        "UPDATE jobs SET state=?, retire_reason=?, superseded_by=?, "
        "result=?, paused=0, updated_at=? WHERE id=? AND state=?",
        (state, reason, superseded_by, result, now(), jid, row["state"]))
    if cur.rowcount != 1:
        raise ValueError(f"#{jid} changed state concurrently "
                         f"(was {row['state']}); re-check and retry")
    event(c, jid, f"state={state} superseded_by={superseded_by} "
                  f"from={row['state']} reason={reason}")
    if superseded_by:
        _repoint_dependents(c, jid, int(superseded_by))
    return state


def _repoint_dependents(c, jid, keeper_id):
    """Move deps on a superseded job to its keeper, so dependents wait
    for the work that will actually land. Terminal dependents untouched."""
    n = 0
    for r in c.execute("SELECT id,state,deps FROM jobs WHERE deps LIKE ?",
                       (f"%{jid}%",)).fetchall():
        if r["id"] == jid or r["state"] in RETIRED_STATES + ("done",):
            continue
        try:
            deps = json.loads(r["deps"] or "[]")
        except Exception:
            continue
        if jid not in deps:
            continue
        new = []
        for d in deps:
            d = keeper_id if d == jid else d
            if d == r["id"] or d in new:
                continue  # never self-dep, never duplicate
            new.append(d)
        _write(c, "UPDATE jobs SET deps=?, updated_at=? WHERE id=?",
               (json.dumps(new), now(), r["id"]))
        event(c, r["id"], f"dep #{jid} superseded by #{keeper_id}; "
                          "dep repointed to keeper")
        n += 1
    return n


def meta_get(c, k, d=None):
    r = c.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
    return r["v"] if r else d


def meta_set(c, k, v):
    _write(c, "INSERT INTO meta(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)))


def export_snapshot(c, path, tier):
    """TSV for the Skynet driver: one job per line, deps already resolved."""
    t = now()
    lines = ["# id\tparent\tsize\tmin_model\tkind\tstate\tready\tnchildren\tmorder\tseq\ttitle"]
    for r in c.execute("SELECT * FROM jobs ORDER BY priority DESC,morder,COALESCE(parent_id,id),parent_id IS NOT NULL,seq,id"):
        # Malformed-row guard (2026-12-11): job #9722 (NULL title, state=runnable,
        # inserted bypassing add_job) crashed this export every dev mesh cycle.
        # Coerce NULLs, warn loudly, never let one bad row stall a lane.
        title = (r["title"] or "").replace("\t", " ")
        state = r["state"] or "pending"
        if not title or state not in KNOWN_STATES or r["size"] is None or r["min_model"] is None:
            print("export_snapshot: malformed job row id=%s title=%r state=%r size=%r min_model=%r - coerced, needs repair"
                  % (r["id"], r["title"], r["state"], r["size"], r["min_model"]),
                  file=sys.stderr)
        try:
            nxt = r["next_try_at"]
            due = (nxt is None or nxt <= t)
            _await_split = False
            if state == "pending" and (r["size"] or "S") == "S":
                try:
                    _await_split = len((json.loads(r["spec"] or "{}") or {}).get("units") or []) >= 2
                except Exception:
                    pass
            ready = int(state == "pending" and not r["paused"] and due and not _await_split
                        and not is_ask_ariel(r) and deps_done(c, r))
        except Exception as e:  # one bad row must never kill the export
            print("export_snapshot: job id=%s readiness check failed (%r) - ready=0" % (r["id"], e), file=sys.stderr)
            ready = 0
        nch = c.execute("SELECT COUNT(*) FROM jobs WHERE parent_id=?", (r["id"],)).fetchone()[0]
        lines.append("\t".join(str(x) for x in [r["id"], r["parent_id"] or 0, r["size"] or "S", r["min_model"] or "tiny",
                                                r["kind"] or "doc", state, ready, nch, r["morder"] or 0, r["seq"] or 0,
                                                title]))
    Path(path).write_text("\n".join(lines) + "\n")


def export_units(c, path):
    """Decomposition units of undecomposed parents, for the Skynet driver.
    Rule 3 (2026-12-26): S parents with >=2 units decompose too; M+ always."""
    lines = ["# parent\tunit_type\tname\ttarget\thard"]
    for r in c.execute("SELECT * FROM jobs WHERE state='pending'"):
        if c.execute("SELECT COUNT(*) FROM jobs WHERE parent_id=?", (r["id"],)).fetchone()[0]:
            continue
        try:
            _spec = json.loads(r["spec"] or "{}")
        except Exception:
            continue  # plain-text spec: not a decomposer parent, no units
        _units = _spec.get("units", []) if isinstance(_spec, dict) else []
        if r["size"] == "S" and len(_units) < 2:
            continue
        for u in _units:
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
        if par is None or children(c, pid) or par["state"] != "pending":
            continue  # stale-plan guard: never split running/done parent
        pspec = json.loads(par["spec"] or "{}"); pdeps = json.loads(par["deps"] or "[]")
        prev = None
        made_ids = []  # (real job id, kind) of every inserted child
        for seq, kind, mm, dep_prev, target, uname, title in sorted(kids):
            unit = next((u for u in pspec.get("units", []) if u["name"] == uname), {})
            spec = {"target": target, "unit": uname, "context": unit.get("context", pspec.get("context", [])),
                    "detail": unit.get("detail", ""), "parent_goal": par["title"]}
            if unit.get("large_justification") or pspec.get("large_justification"):
                spec["large_justification"] = unit.get("large_justification") or pspec.get("large_justification")
            deps = list(pdeps)  # all children inherit parent deps (job 2157 intent)
            if dep_prev and prev:
                deps.append(prev)
            prev = add_job(c, title, "S", mm, kind, par["milestone"], par["morder"], pid, seq, deps, spec,
                           priority=int(row_get(par, "priority", 0) or 0))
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
                    pid, seq, list(pdeps) + design_ids, spec,
                    priority=int(row_get(par, "priority", 0) or 0))
            made += 1
            n_kids += 1
        set_state(c, pid, "split", result=f"decomposed into {n_kids} S jobs")
    return made


def unblock_for_tier(c, tier):
    n = 0
    for r in c.execute("SELECT * FROM jobs WHERE state='blocked-needs-bigger-model'").fetchall():
        # Jobs that exhausted attempts AT large are Colab-bound: hold them
        # until their backoff expires instead of bouncing pending<->blocked
        # every cycle (#186 spin loop, fix 2026-12-02).
        if (r["next_try_at"] or 0) > time.time():
            continue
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
    a.add_argument("--large-justification", default="")
    a.add_argument("--priority", type=int, default=0)
    a.add_argument("--morder", type=int, default=999)
    a.add_argument("--parent", type=int, default=None)
    l = sp.add_parser("list", help="list jobs")
    l.add_argument("--state"); l.add_argument("--size"); l.add_argument("--milestone"); l.add_argument("--all", action="store_true")
    l.add_argument("--top", action="store_true", help="only top-level (parents and standalone S jobs)")
    s = sp.add_parser("show", help="show one job, its children and log"); s.add_argument("id", type=int)
    r = sp.add_parser("retry", help="put a failed/review/blocked job back to pending (large resets to mid)"); r.add_argument("id", type=int)
    r.add_argument("--keep-model", action="store_true", help="keep min_model=large instead of resetting to mid")
    p = sp.add_parser("pause", help="pause a job, or the whole queue with no id"); p.add_argument("id", type=int, nargs="?")
    u = sp.add_parser("resume", help="resume a job, or the whole queue"); u.add_argument("id", type=int, nargs="?")
    sp.add_parser("counts", help="counts by size and state")
    sp.add_parser("status", help="queue status summary")
    d = sp.add_parser("done", help="mark done; ops/security/code need --proof or --waiver else merged-unproven"); d.add_argument("id", type=int)
    d.add_argument("--proof", default=""); d.add_argument("--waiver", default="")
    rt = sp.add_parser("retire", help="terminal non-landed retirement (duplicate/garbage/already-existing); excluded from done/landed counts")
    rt.add_argument("id", type=int); rt.add_argument("--reason", required=True)
    su = sp.add_parser("supersede", help="terminal non-landed: this job's work is carried by keeper --by; dependents repoint to keeper")
    su.add_argument("id", type=int); su.add_argument("--by", type=int, required=True)
    su.add_argument("--reason", default="")
    sp.add_parser("next", help="show what the worker would try next")
    sp.add_parser("pr-status", help="ready/quarantine PR row counts (pr_hold)")
    pz = sp.add_parser("pr-reconcile-zombies",
                       help="requeue recoverable zombie ready rows, quarantine dead ones")
    pz.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    c = db()
    with c:
        if args.cmd == "add":
            spec = {"target": args.target, "detail": args.detail}
            if args.large_justification:
                spec["large_justification"] = args.large_justification
            if args.size != "S":
                spec["units"] = [{"type": "doc", "name": "design", "target": args.target or "docs/os/" + slugify(args.title) + ".md"}]
            try:
                jid = add_job(c, args.title, args.size, args.model, args.kind, args.milestone, args.morder, args.parent, 0, args.after, spec, gate="strict", priority=args.priority)
            except SpecRejected as _e:
                import spec_gate as _sg
                print("REJECTED by gate 1 (pre-queue diagnostics); job not queued:\n" + _sg.format_report(_e.report), file=sys.stderr)
                sys.exit(2)
            print(f"added #{jid}" + (" (will be split into S jobs before it runs)" if args.size != "S" else ""))
        elif args.cmd == "list":
            q = "SELECT * FROM jobs WHERE 1=1"; v = []
            if args.state: q += " AND state=?"; v.append(args.state)
            if args.size: q += " AND size=?"; v.append(args.size)
            if args.milestone: q += " AND milestone=?"; v.append(args.milestone)
            if args.top: q += " AND parent_id IS NULL"
            elif not (args.all or args.state or args.size or args.milestone):
                q += " AND state NOT IN ('done','retired','superseded')"
            q += " ORDER BY priority DESC,morder,COALESCE(parent_id,id),parent_id IS NOT NULL,seq,id"
            for row in c.execute(q, v):
                print(fmt(row))
        elif args.cmd == "show":
            row = get(c, args.id)
            if not row: sys.exit(f"no job #{args.id}")
            for k in row.keys():
                if row[k] not in (None, "", "[]", "{}"):
                    val = row[k]
                    if k in ("created_at", "updated_at", "next_try_at") and val not in (None, "", 0, 0.0):
                        try:
                            val = time.strftime("%Y-%m-%d %H:%M %Z", time.localtime(float(val)))
                        except (TypeError, ValueError, OSError):
                            pass
                    print(f"{k:>12}: {val}")
            for ch in children(c, args.id):
                print("   child " + fmt(ch))
            for e in c.execute("SELECT * FROM events WHERE job_id=? ORDER BY id DESC LIMIT 15", (args.id,)):
                print(time.strftime("  %m-%d %H:%M ", time.localtime(e["ts"])) + e["msg"][:200])
        elif args.cmd == "retry":
            try:
                _old, _new = retry_job(c, args.id, keep_model=args.keep_model)
            except ValueError as _e:
                sys.exit(str(_e))
            print(f"#{args.id} -> pending" + (f" (min_model {_old} -> {_new})" if _old != _new else ""))
        elif args.cmd in ("pause", "resume"):
            val = 1 if args.cmd == "pause" else 0
            if args.id is None:
                meta_set(c, "paused", val); print("queue " + ("paused" if val else "resumed"))
            else:
                c.execute("UPDATE jobs SET paused=? WHERE id=? OR parent_id=?", (val, args.id, args.id))
                event(c, args.id, args.cmd); print(f"#{args.id} {args.cmd}d (with its children)")
        elif args.cmd in ("retire", "supersede"):
            try:
                if args.cmd == "retire":
                    _st = retire_job(c, args.id, args.reason)
                else:
                    _st = retire_job(c, args.id,
                                     args.reason or f"duplicate/superseded; keeper #{args.by} carries the work",
                                     superseded_by=args.by)
            except ValueError as _e:
                sys.exit(str(_e))
            rollup(c); print(f"#{args.id} -> {_st}")
        elif args.cmd == "done":
            _r = "marked done by hand"
            if args.proof: _r += f"; proof: {args.proof}"
            if args.waiver: _r += f"; waiver: {args.waiver}"
            try:
                _st = set_state(c, args.id, "done", result=_r)
            except ValueError as _e:
                sys.exit(str(_e))
            rollup(c); print(f"#{args.id} -> {_st}")
        elif args.cmd in ("counts", "status"):
            print("size  " + "".join(f"{s[:12]:>13}" for s in STATES) + "    total")
            for z in SIZES:
                row = [c.execute("SELECT COUNT(*) FROM jobs WHERE size=? AND state=?", (z, s)).fetchone()[0] for s in STATES]
                print(f"{z:<5} " + "".join(f"{n:>13}" for n in row) + f"{sum(row):>9}")
            tot = c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            print(f"total jobs: {tot}; queue paused: {meta_get(c, 'paused', '0') == '1'}; fail streak: {meta_get(c, 'fail_streak', '0')}")
            if args.cmd == "status":
                print("last cycle:", meta_get(c, "last_cycle", "never"))
                print("watchdog:", watchdog_metrics(c))
                _br = blocked_report(c)
                if _br:
                    print(f"blocked >6h needing decomposition/Muse backend: {len(_br)}")
                    for _b in _br[:20]:
                        print(f"  #{_b['id']} [{_b['blocked_hours']}h] {_b['title'][:90]}")
        elif args.cmd == "pr-status":
            import pr_hold as _ph
            print(json.dumps(_ph.pr_status(c), indent=1))
        elif args.cmd == "pr-reconcile-zombies":
            import pr_hold as _ph
            print(json.dumps(_ph.reconcile_zombies(c, dry_run=args.dry_run),
                             indent=1))
        elif args.cmd == "next":
            t = now()
            for row in c.execute("SELECT * FROM jobs WHERE state='pending' AND size='S' AND paused=0 ORDER BY priority DESC,morder,COALESCE(parent_id,id),seq,id"):
                nxt = row["next_try_at"]
                if nxt is not None and nxt > t:
                    continue
                if is_ask_ariel(row):
                    continue
                if deps_done(c, row):
                    print(fmt(row)); break
            else:
                print("nothing ready")


if __name__ == "__main__":
    main()
