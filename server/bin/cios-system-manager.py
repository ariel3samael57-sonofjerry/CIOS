#!/usr/bin/env python3
"""CIOS System Manager — ONE consolidated self-auditing service.

Owns, in a single cycle: decision watchdog (R1-R13), system audit (S1-S6),
OTAN proof gate, and the audit->classify->repair->verify->learn loop
(auto-queue deduped repair jobs, safe auto-repairs, DONE-PROOF closure
gate, recurrence escalation, proof scoreboard, daily digest, weekly audit).

Deterministic, no LLM. Guards: no money/live-trading/safety/firewall/
external/delete autonomous actions; rate-capped auto-queueing; kill switch
file; queue.db read-only (writes only via cq/priority_lane CLIs).
Standard: cios-self-auditing-standard.md (2026-12-26).
"""
import collections, hashlib, json, os, re, socket, sqlite3, subprocess, sys, threading, time
from pathlib import Path

BASE = Path(os.environ.get("CSM_DIR", "/root/cios/state/system-manager"))
CONFIG_P = BASE / "config.json"
STATE_P = BASE / "state.json"
LEDGER_P = BASE / "ledger.jsonl"
ALERT_P = BASE / "alert.json"
KILL_P = BASE / "KILL"
DIGEST_P = BASE / "digest.txt"
DB = os.environ.get("CSM_DB", "/root/cios/queue/queue.db")
CQ = os.environ.get("CSM_CQ", "/root/cios/bin/cq")
PRIORITY_LANE = os.environ.get("CSM_PRIORITY_LANE", "/root/cios/queue/priority_lane.py")
SCOREBOARD = Path(os.environ.get("CSM_SCOREBOARD", "/root/cios/state/proof-scoreboard.json"))
DRY = os.environ.get("CSM_DRY", "") == "1"

DEFAULT_CONFIG = {
    "max_new_jobs_per_run": 3,
    "max_new_jobs_per_day": 10,
    "max_auto_repairs_per_run": 20,
    "proof_clear_runs_required": 2,
    "circuit_breaker_recurrence": 3,
    "thresholds": {"blocked_age_h": 24, "ready_pr_max": 400, "dup_group_min": 4,
                   "drought_landed_2h": 5, "drought_runnable_min": 100,
                   "disk_used_pct": 85, "load_per_cpu": 2.0, "backup_age_h": 96,
                   "log_mb": 200, "doc_p1_share_max": 0.25,
                   "doc_stale_age_h": 48, "doc_p1_min_pending": 20},
    # safe auto-repair allowlist: restart failed units matching these only.
    # Trading/bot/security units are NEVER auto-restarted.
    "auto_restart_units": ["cios-uniswap-lp-scanner.service", "cios-arp.service",
        "cios-bgp.service", "cios-timecore.service",
        "cios-phone-tunnel-watch.service", "cios-localgov-watch.service"],
    # failed oneshot cios services: reset-failed only (executes nothing),
    # excluding security/OTAN where failed state is the proof signal
    "reset_failed_exclude_substrings": ["otan", "govban", "detect", "seal-siege",
        "scout", "mss", "wg0", "conduct", "phone-dns-purge"],
    "auto_restart_timer_prefix": "cios-",
    "never_auto_restart_substrings": ["forex", "kraken", "okx", "trading", "bot",
                                      "agent", "govban", "wireguard", "dnsmasq",
                                      "ssh", "otan-match", "seal-siege"],
    "divergence_pairs": [
        ["/root/cios/queue/worker.py", "/root/cios/repo/queue/worker.py"],
        ["/root/cios/queue/cq.py", "/root/cios/repo/queue/cq.py"],
        ["/root/cios/bin/cios-system-manager.py", "/root/cios/repo/bin/cios-system-manager.py"],
        ["/root/cios/security/siege-intel/nation/run_match.sh",
         "/root/cios/repo/security/siege-intel/nation/run_match.sh"]],
    "backup_dirs": ["/root/cios/backups", "/root/backups"],
    "backup_globs": ["/root/server-backup-*"],
    "weekly_audit_weekday": 0,  # Monday
}

# rule -> (root-cause class, delay-cost base, route)
# route: auto | queue | human-prep (queue a decision packet, act = human)
RULES = {
    "R1-zero-attempt-blocked": ("capability-guess", 90, "queue"),
    "R2-blocked-aging": ("silent-dead-end", 85, "queue"),
    "R3-format-failure-escalated": ("format-spec", 80, "queue"),
    "R4-priority-orphan": ("decision-rule", 60, "auto"),
    "R5-duplicate-target": ("duplicate", 40, "queue"),
    "R6-ready-pr-pileup": ("capacity-drain", 95, "queue"),
    "R7-landing-drought": ("capacity-backend", 100, "queue"),
    "R8-backend-benched-jobs-waiting": ("capacity-backend", 75, "queue"),
    "R9-forex-floor-violated": ("decision-rule", 98, "queue"),
    "R9-p1-sorted-last": ("decision-rule", 92, "queue"),
    "R10-priority-inflation": ("decision-rule", 55, "queue"),
    "R10-doc-p1-dilution": ("decision-rule", 55, "queue"),
    "R11-empty-target-code-ops": ("format-spec", 45, "queue"),
    "R12-retry-burn": ("silent-dead-end", 70, "queue"),
    "R13-merge-only-done": ("false-done", 88, "queue"),
    "S1-failed-unit": ("service-health", 65, "auto-or-queue"),
    "S2-timer-never-ran": ("service-health", 50, "queue"),
    "S3-live-not-in-repo": ("divergence", 86, "queue"),
    "S3-repo-live-diverged": ("divergence", 86, "queue"),
    "S4-backup-missing": ("backup", 94, "human-prep"),
    "S4-backup-stale": ("backup", 94, "human-prep"),
    "S5-disk-headroom": ("capacity-host", 89, "human-prep"),
    "S5-load-headroom": ("capacity-host", 84, "queue"),
    "S6-log-growth": ("capacity-host", 30, "auto"),
    "S7-stuck-activating": ("service-health", 72, "queue"),
    "OTAN-proof-gate": ("false-done", 93, "queue"),
}
# Existing open jobs already covering a rule: link, never duplicate-queue.
KNOWN_COVERAGE = {
    "R6-ready-pr-pileup": [17280], "R7-landing-drought": [17087],
    "S3-live-not-in-repo": [17277], "S3-repo-live-diverged": [17277],
    "S4-backup-stale": [17276], "S4-backup-missing": [17276],
    "S5-load-headroom": [17275], "R9-p1-sorted-last": [],
    "R13-merge-only-done": [17094],
}
OPEN_STATES = ("pending", "running", "ready-for-pr", "review", "needs-review",
               "blocked-needs-bigger-model", "split")
FORMAT_PATTERNS = ("diff does not apply", "already exists", "already present", "No valid patches")
# signatures aggregated to rule level (per-job keys would flood the queue)
AGGREGATE_RULES = {r for r in RULES if r.startswith("R")} | {"S2-timer-never-ran"}

# --- R10 doc-p1 dilution (2026-12-26, measured: 168/385 p1 pending were
# kind=doc, median age 9.3d; fresh doc p1 were <0.13d, next-oldest 2.27d,
# so 48h sits in the bimodal gap). Stale doc = doc kind/title pattern,
# created >48h ago, never forex/security (title/kind pattern or morder
# floor -10/-15) and never code/test kind. Stale docs de-prioritized to
# priority=0 keep morder=0, still ahead of the p0 morder>=80 bulk.
# R4 must not re-flag them (162/168 sat under a p1 parent), except a
# stale doc gating a pending forex/security dependent stays p1.
DOC_TITLE_RE = re.compile(
    r"write doc|design doc|documentation|\breadme\b|doc section", re.I)
PROTECTED_RE = re.compile(
    r"forex|oanda|\bscalp\b|security|\botan\b|bughunt|sshd|dnsmasq|cve-\d", re.I)


def is_doc_job(kind, title):
    return kind == "doc" or bool(DOC_TITLE_RE.search(title or ""))


def is_stale_doc(kind, title, created_at, now, stale_h):
    if kind in ("code", "test"):
        return False
    if not is_doc_job(kind, title):
        return False
    if PROTECTED_RE.search(f"{title or ''} {kind or ''}"):
        return False
    return bool(created_at) and (now - created_at) > stale_h * 3600


def load(p, d):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return d


def sh(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as e:
        return 1, str(e)


def sha(p):
    try:
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    except OSError:
        return None


# ---------------- module 1: decision watchdog (R1-R13) ----------------
def decision_check(db, now, th):
    stale_h = th.get("doc_stale_age_h", 48)
    findings = []
    def fire(rule, key, evidence):
        findings.append({"rule": rule, "key": str(key), "evidence": evidence})
    blocked = db.execute(
        "SELECT id,attempts,priority,updated_at,result FROM jobs "
        "WHERE state='blocked-needs-bigger-model'").fetchall()
    for r in blocked:
        if r["attempts"] == 0:
            fire("R1-zero-attempt-blocked", r["id"],
                 {"priority": r["priority"], "age_h": round((now - r["updated_at"]) / 3600, 1)})
        if now - r["updated_at"] > th["blocked_age_h"] * 3600:
            fire("R2-blocked-aging", r["id"],
                 {"age_h": round((now - r["updated_at"]) / 3600, 1), "priority": r["priority"]})
        res = r["result"] or ""
        if any(p in res for p in FORMAT_PATTERNS):
            fire("R3-format-failure-escalated", r["id"],
                 {"pattern": next(p for p in FORMAT_PATTERNS if p in res)})
    # ids a pending forex/security job depends on: their doc gate stays p1
    protected_gated = set()
    for r in db.execute("SELECT title,kind,morder,deps FROM jobs "
                        "WHERE state='pending'"):
        if (r["morder"] or 0) <= -10 or PROTECTED_RE.search(
                f"{r['title'] or ''} {r['kind'] or ''}"):
            try:
                deps = json.loads(r["deps"] or "[]")
            except Exception:
                deps = []
            protected_gated.update(d for d in deps if isinstance(d, int))
    for r in db.execute(
            "SELECT c.id,c.kind,c.title,c.created_at,c.morder "
            "FROM jobs c JOIN jobs p ON c.parent_id=p.id "
            "WHERE p.priority=1 AND c.priority=0 AND c.state IN ('pending','running')"):
        if (r["morder"] or 0) > -10 and r["id"] not in protected_gated and \
                is_stale_doc(r["kind"], r["title"], r["created_at"], now, stale_h):
            continue  # deliberately de-prioritized stale doc (R10), not an orphan
        fire("R4-priority-orphan", r["id"], {})
    tg = collections.Counter()
    for (spec,) in db.execute("SELECT spec FROM jobs WHERE state='pending'"):
        try:
            t = json.loads(spec).get("target", "")
        except Exception:
            t = ""
        if t:
            tg[t] += 1
    for t, n in tg.items():
        if n >= th["dup_group_min"]:
            fire("R5-duplicate-target", t, {"pending_jobs": n})
    rfp = db.execute("SELECT count(*) n, min(updated_at) oldest FROM jobs "
                     "WHERE state='ready-for-pr'").fetchone()
    if rfp["n"] > th["ready_pr_max"]:
        fire("R6-ready-pr-pileup", "queue",
             {"count": rfp["n"],
              "oldest_d": round((now - rfp["oldest"]) / 86400, 1) if rfp["oldest"] else None})
    flow = load("/root/cios/state/queue-flow-watch.json", {})
    if flow.get("runnable", 0) >= th["drought_runnable_min"] and \
            flow.get("landed_2h", 99) < th["drought_landed_2h"]:
        fire("R7-landing-drought", "queue",
             {"runnable": flow["runnable"], "landed_2h": flow.get("landed_2h"),
              "landed_24h": flow.get("landed_24h")})
    usage = load("/root/cios/state/model-usage.json", {})
    benched = [k for k, v in usage.items()
               if isinstance(v, dict) and (v.get("benched") or v.get("exhausted"))]
    if blocked and benched:
        fire("R8-backend-benched-jobs-waiting", ",".join(sorted(benched)),
             {"blocked_jobs": len(blocked), "benched": benched})
    for r in db.execute("SELECT id,title,morder,priority,updated_at FROM jobs "
                        "WHERE state='pending'"):
        t = (r["title"] or "").lower()
        age_h = (now - r["updated_at"]) / 3600
        if age_h <= 1:
            continue
        if any(k in t for k in ("forex", "oanda", "scalp")) and r["morder"] > -15:
            fire("R9-forex-floor-violated", r["id"],
                 {"morder": r["morder"], "age_h": round(age_h, 1)})
        elif r["priority"] == 1 and r["morder"] >= 999:
            fire("R9-p1-sorted-last", r["id"],
                 {"morder": r["morder"], "age_h": round(age_h, 1)})
    p1_rows = list(db.execute("SELECT kind,title FROM jobs "
                              "WHERE state='pending' AND priority=1"))
    p1 = len(p1_rows)
    doc_p1 = sum(1 for r in p1_rows if is_doc_job(r["kind"], r["title"]))
    doc_p1_share = round(doc_p1 / p1, 4) if p1 else 0.0
    if p1 > 50:
        fire("R10-priority-inflation", "queue",
             {"p1_pending": p1, "doc_p1_pending": doc_p1,
              "doc_p1_share": doc_p1_share})
    if p1 >= th.get("doc_p1_min_pending", 20) and \
            doc_p1_share > th.get("doc_p1_share_max", 0.25):
        fire("R10-doc-p1-dilution", "queue",
             {"p1_pending": p1, "doc_p1_pending": doc_p1,
              "doc_p1_share": doc_p1_share,
              "doc_p1_share_max": th.get("doc_p1_share_max", 0.25),
              "doc_stale_age_h": stale_h})
    empty_t = 0
    for (spec,) in db.execute("SELECT spec FROM jobs WHERE state='pending' "
                              "AND kind IN ('code','ops')"):
        try:
            t = json.loads(spec).get("target", "")
        except Exception:
            t = ""
        if not t:
            empty_t += 1
    if empty_t > 0:
        fire("R11-empty-target-code-ops", "queue", {"count": empty_t})
    for r in db.execute("SELECT id,attempts FROM jobs WHERE state='pending' "
                        "AND attempts>=8"):
        fire("R12-retry-burn", r["id"], {"attempts": r["attempts"]})
    for r in db.execute(
            "SELECT id,kind,result FROM jobs WHERE state='done' AND updated_at>? "
            "AND (kind='ops' OR title LIKE '%SEC-%')", (now - 7 * 86400,)):
        res = (r["result"] or "").lower()
        if "squash-merged" in res and not any(
                w in res for w in ("live", "deploy", "systemctl", "exit 0", "sha256", "proof")):
            fire("R13-merge-only-done", r["id"], {"kind": r["kind"]})
    metrics = {"blocked_total": len(blocked), "ready_for_pr": rfp["n"],
               "p1_pending": p1, "doc_p1_pending": doc_p1,
               "doc_p1_share": doc_p1_share,
               "landed_2h": flow.get("landed_2h"),
               "landed_24h": flow.get("landed_24h")}
    return findings, metrics


# ---------------- module 2: system audit (S1-S6) ----------------
def system_check(now, cfg):
    th = cfg["thresholds"]
    findings = []
    def fire(rule, key, evidence):
        findings.append({"rule": rule, "key": str(key), "evidence": evidence})
    _, out = sh(["systemctl", "--failed", "--no-legend", "--plain"], 30)
    for line in out.splitlines():
        if line.strip():
            fire("S1-failed-unit", line.split()[0], {})
    _, out = sh(["systemctl", "list-timers", "--all", "--no-legend", "--plain"], 30)
    for line in out.splitlines():
        timers = [p for p in line.split() if p.endswith(".timer") and p.startswith("cios-")]
        if timers and "n/a" in line:
            fire("S2-timer-never-ran", timers[0], {"line": line[:160]})
    _, out = sh(["systemctl", "list-units", "cios-*.service", "--state=activating",
                 "--no-legend", "--plain"], 30)
    for line in out.splitlines():
        if line.strip():
            unit = line.split()[0]
            _, ts = sh(["systemctl", "show", unit, "-p",
                        "ActiveEnterTimestampMonotonic"], 30)
            try:
                entered = int(ts.split("=")[1]) / 1e6
                uptime = float(Path("/proc/uptime").read_text().split()[0])
                age_min = round((uptime - entered) / 60, 1)
            except Exception:
                age_min = None
            if age_min is not None and age_min > 30:
                fire("S7-stuck-activating", unit, {"activating_min": age_min})
    for live, repo in cfg["divergence_pairs"]:
        lh, rh = sha(live), sha(repo)
        if lh and rh is None:
            fire("S3-live-not-in-repo", live, {"live_sha": lh[:12]})
        elif lh and rh and lh != rh:
            fire("S3-repo-live-diverged", live,
                 {"live_sha": lh[:12], "repo_sha": rh[:12]})
    newest = None
    import glob as _g
    for pat in cfg["backup_globs"]:
        for d in _g.glob(pat):
            try:
                m = Path(d).stat().st_mtime
            except OSError:
                continue
            newest = m if newest is None else max(newest, m)
    for d in cfg["backup_dirs"]:
        p = Path(d)
        if p.is_dir():
            for f in p.rglob("*"):
                try:
                    if f.is_file():
                        m = f.stat().st_mtime
                        newest = m if newest is None else max(newest, m)
                except OSError:
                    pass
    if newest is None:
        fire("S4-backup-missing", "no-backup-files", {"dirs": cfg["backup_dirs"]})
    elif now - newest > th["backup_age_h"] * 3600:
        fire("S4-backup-stale", "newest", {"age_h": round((now - newest) / 3600, 1)})
    metrics = {}
    try:
        st = os.statvfs("/")
        used = 100 * (1 - st.f_bavail / st.f_blocks)
        metrics["disk_used_pct"] = round(used, 1)
        if used > th["disk_used_pct"]:
            fire("S5-disk-headroom", "/", {"used_pct": round(used, 1)})
        load1 = os.getloadavg()[0]
        cpus = os.cpu_count() or 1
        metrics["load1"] = round(load1, 2)
        if load1 / cpus > th["load_per_cpu"]:
            fire("S5-load-headroom", "load1", {"load1": round(load1, 2), "cpus": cpus})
        # swap
        mem = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, _, v = line.partition(":")
            mem[k] = int(v.split()[0]) if v.split() else 0
        if mem.get("SwapTotal"):
            metrics["swap_used_pct"] = round(
                100 * (1 - mem.get("SwapFree", 0) / mem["SwapTotal"]), 1)
    except Exception:
        pass
    for base in ("/root/cios/out", "/root/cios/state"):
        p = Path(base)
        if p.is_dir():
            for f in p.rglob("*.log*"):
                try:
                    if f.is_file() and f.stat().st_size > th["log_mb"] * 1024 * 1024:
                        fire("S6-log-growth", str(f),
                             {"mb": round(f.stat().st_size / 1048576)})
                except OSError:
                    pass
    return findings, metrics


# ---------------- module 3: OTAN proof gate ----------------
OTAN_LIVE = ["/root/cios/security/siege-intel/nation/run_match.sh",
             "/root/cios/security/siege-intel/nation/nation_match.seal"]
OTAN_BASELINE = {
    "run_match.sh": "bb88bd321558ae26e31dff1ce76a44720a35b6c042a9851b1e7e80c525051fd7",
    "nation_match.seal": "4b6067b1d7c69c95a6b682fef4c4517188d115002446a59e8fb6de9fc1470e79"}


def otan_check(db, now, prev):
    hashes = {Path(p).name: sha(p) for p in OTAN_LIVE}
    changed = any(hashes[k] != v for k, v in OTAN_BASELINE.items())
    _, out = sh(["systemctl", "show", "cios-otan-match", "-p", "Result",
                 "-p", "ExecMainStatus", "-p", "ExecMainExitTimestamp",
                 "-p", "ActiveState"], 30)
    svc = dict(l.split("=", 1) for l in out.strip().splitlines() if "=" in l)
    hourly_ok = svc.get("Result") == "success" and svc.get("ExecMainStatus") == "0"
    changed_at = prev.get("hashes_changed_at")
    if changed and prev.get("hashes") != hashes:
        changed_at = int(now)
    eligible = bool(changed and hourly_ok and changed_at)
    rows = db.execute(
        "SELECT id,state,pr_number FROM jobs WHERE (title LIKE '%OTAN%' OR "
        "slug LIKE '%otan%') AND id>=17081 ORDER BY id").fetchall()
    open_repairs = [r[0] for r in rows if r[1] not in ("done", "failed")]
    verdicts, reopened, findings = {}, [], []
    for jid, state, pr in rows:
        if state == "done":
            verdicts[str(jid)] = {"state": state, "pr": pr,
                                  "gate": "PASS" if eligible else "FAIL-unproven"}
            if not eligible:
                findings.append({"rule": "OTAN-proof-gate", "key": str(jid),
                                 "evidence": {"changed": changed,
                                              "hourly_ok": hourly_ok}})
                if not any(o > jid for o in open_repairs) and not DRY:
                    rc, o = sh([CQ, "retry", str(jid)])
                    reopened.append({"id": jid, "rc": rc, "out": o[:200]})
        else:
            verdicts[str(jid)] = {"state": state, "pr": pr, "gate": "open"}
    if not hourly_ok:
        findings.append({"rule": "OTAN-proof-gate", "key": "hourly",
                         "evidence": {"result": svc.get("Result"),
                                      "exit_ts": svc.get("ExecMainExitTimestamp")}})
    state = {"checked_at": int(now), "hashes": hashes, "hashes_changed": changed,
             "hashes_changed_at": changed_at, "hourly": svc,
             "hourly_ok": hourly_ok, "eligible_to_close": eligible,
             "repairs": verdicts, "reopened": reopened}
    return findings, state


# ---------------- module 4: the loop ----------------
def aggregate(findings):
    """Collapse per-job keys into rule-level signatures; keep samples."""
    sigs = {}
    for f in findings:
        rule = f["rule"]
        sig = rule if rule in AGGREGATE_RULES else f"{rule}:{f['key']}"
        s = sigs.setdefault(sig, {"sig": sig, "rule": rule, "count": 0,
                                  "sample_keys": [], "evidence": f["evidence"]})
        s["count"] += 1
        if len(s["sample_keys"]) < 10:
            s["sample_keys"].append(f["key"])
    return sigs


def job_state(db, jid):
    r = db.execute("SELECT state,title FROM jobs WHERE id=?", (jid,)).fetchone()
    return (r[0], r[1]) if r else (None, None)


def find_open_job(db, marker):
    r = db.execute(
        "SELECT id FROM jobs WHERE title LIKE ? AND state IN (%s) ORDER BY id DESC"
        % ",".join("?" * len(OPEN_STATES)),
        (f"%{marker}%",) + OPEN_STATES).fetchone()
    return r[0] if r else None


def queue_repair(sig_info, entry, tier):
    rule = sig_info["rule"]
    cls, base, route = RULES.get(rule, ("unclassified", 50, "queue"))
    marker = f"[self-audit:{sig_info['sig']}]"
    if tier >= 2:
        title = f"RULE CHANGE {marker} {rule} recurred x{entry.get('recurrence', 0)}: " \
                f"fix decision rule/threshold, not instance"
    else:
        title = f"SELF-AUDIT REPAIR {marker} {rule} ({cls})"
    detail = (
        f"Auto-queued by cios-system-manager {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}. "
        f"Signature {sig_info['sig']}, root-cause class {cls}, route {route}, "
        f"response tier {tier}, recurrence {entry.get('recurrence', 0)}. "
        f"Evidence: count={sig_info['count']} sample_keys={sig_info['sample_keys']} "
        f"evidence={json.dumps(sig_info['evidence'])[:400]}. "
        "Rules: diagnostics-first, decompose to S/mid-or-tiny, format/spec failures "
        "NEVER escalate model tier (re-spec edit-existing), anti-stub, landed=live "
        "proof only. DONE-PROOF: this job cannot close until the invariant clears "
        "for 2 consecutive system-manager runs; merge alone reopens it. "
        "Guards untouched: paper-only, no money/live/safety/firewall/external/delete "
        "autonomous action; human-prep route = prepare decision packet only.")
    if DRY:
        return None, f"dry-run would queue: {title}"
    rc, out = sh([CQ, "add", "--size", "S", "--model", "mid", "--kind", "ops",
                  "--detail", detail, title])
    m = re.search(r"#(\d+)", out)
    jid = int(m.group(1)) if m else None
    if jid and base >= 80:  # delay-cost priority
        sh([sys.executable, PRIORITY_LANE, "flag", str(jid)])
    return jid, out[:200]


def auto_repair(sig_info, cfg, budget):
    """Safe allowlist only. Returns (actions, budget_left)."""
    actions = []
    rule = sig_info["rule"]
    if rule == "R4-priority-orphan":
        for key in sig_info["sample_keys"]:
            if budget <= 0:
                break
            before = "priority=0"
            if DRY:
                actions.append({"action": "reflag-priority", "key": key, "dry": True})
            else:
                rc, out = sh([sys.executable, PRIORITY_LANE, "flag", str(key)])
                actions.append({"action": "reflag-priority", "key": key,
                                "before": before, "rc": rc, "out": out[:160]})
            budget -= 1
    elif rule == "S1-failed-unit":
        unit = sig_info["sig"].split(":", 1)[1]
        allowed = (unit in cfg["auto_restart_units"] or
                   (unit.startswith(cfg["auto_restart_timer_prefix"]) and
                    unit.endswith(".timer")))
        banned = any(b in unit for b in cfg["never_auto_restart_substrings"])
        reset_excluded = any(b in unit for b in
                             cfg.get("reset_failed_exclude_substrings", []))
        if not allowed and unit.startswith("cios-") and unit.endswith(".service") \
                and not banned and not reset_excluded and budget > 0:
            if DRY:
                actions.append({"action": "reset-failed", "key": unit, "dry": True})
            else:
                rc, out = sh(["systemctl", "reset-failed", unit], 30)
                actions.append({"action": "reset-failed", "key": unit,
                                "before": "failed", "after": "inactive (timer reruns)",
                                "rc": rc, "out": out[:160]})
            budget -= 1
        elif allowed and not banned and budget > 0:
            if DRY:
                actions.append({"action": "restart-unit", "key": unit, "dry": True})
            else:
                rc, out = sh(["systemctl", "restart", unit], 60)
                _, after = sh(["systemctl", "is-active", unit], 30)
                actions.append({"action": "restart-unit", "key": unit,
                                "before": "failed", "after": after,
                                "rc": rc, "out": out[:160]})
            budget -= 1
    elif rule == "S6-log-growth":
        path = sig_info["sig"].split(":", 1)[1]
        # bounded: gzip-copy then copytruncate only plain .log under cios dirs
        if budget > 0 and path.endswith(".log") and \
                (path.startswith("/root/cios/out/") or path.startswith("/root/cios/state/")):
            p = Path(path)
            try:
                before_mb = round(p.stat().st_size / 1048576, 1)
            except OSError:
                before_mb = None
            if DRY:
                actions.append({"action": "rotate-log", "key": path,
                                "before_mb": before_mb, "dry": True})
            elif before_mb:
                arc = f"{path}.{time.strftime('%Y%m%d%H%M%S', time.gmtime())}.gz"
                rc, out = sh(["bash", "-c",
                              f"gzip -c -- {path!r} > {arc!r} && : > {path!r}"], 300)
                after_mb = round(p.stat().st_size / 1048576, 1) if p.exists() else None
                actions.append({"action": "rotate-log", "key": path, "archive": arc,
                                "before_mb": before_mb, "after_mb": after_mb,
                                "rc": rc, "out": out[:160]})
            budget -= 1
    return actions, budget


def update_scoreboard(metrics, rule_counts, now):
    sb = load(SCOREBOARD, {})
    if not sb:
        return None
    cur = {
        "blocked_total": metrics.get("blocked_total"),
        "blocked_aging_24h": rule_counts.get("R2-blocked-aging", 0),
        "zero_attempt_blocked": rule_counts.get("R1-zero-attempt-blocked", 0),
        "format_escalations": rule_counts.get("R3-format-failure-escalated", 0),
        "ready_for_pr": metrics.get("ready_for_pr"),
        "priority_sorted_last": rule_counts.get("R9-p1-sorted-last", 0),
        "p1_pending": metrics.get("p1_pending"),
        "doc_p1_share": metrics.get("doc_p1_share"),
        "forex_floor_violations": rule_counts.get("R9-forex-floor-violated", 0),
        "landing_2h": metrics.get("landed_2h"),
        "landing_24h": metrics.get("landed_24h"),
        "swap_used_pct": metrics.get("swap_used_pct"),
        "repo_live_divergence_sample": sum(
            rule_counts.get(r, 0) for r in
            ("S3-live-not-in-repo", "S3-repo-live-diverged")),
    }
    sb["current"] = {k: v for k, v in cur.items() if v is not None}
    sb["current_at"] = int(now)
    sb["updated_by"] = "cios-system-manager"
    if not DRY:
        SCOREBOARD.write_text(json.dumps(sb, indent=1))
    return sb["current"]


def run_cycle():
    now = time.time()
    BASE.mkdir(parents=True, exist_ok=True)
    cfg = {**DEFAULT_CONFIG, **load(CONFIG_P, {})}
    if KILL_P.exists():
        entry = {"ts": int(now), "event": "kill-switch-on", "dry": DRY}
        if not DRY:
            with LEDGER_P.open("a") as fh:
                fh.write(json.dumps(entry) + "\n")
        print(json.dumps(entry))
        return 0
    state = load(STATE_P, {"signatures": {}, "queued": {}, "weekly_week": None,
                           "digest_date": None, "otan": {}, "runs": 0})
    sigs_state = state.setdefault("signatures", {})
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row

    module_errors = {}
    def supervised(name, fn, fallback):
        try:
            return fn()
        except Exception as e:  # a failing module never kills the service
            module_errors[name] = repr(e)[:300]
            return fallback
    d_find, d_metrics = supervised("decision", lambda: decision_check(db, now, cfg["thresholds"]), ([], {}))
    s_find, s_metrics = supervised("system", lambda: system_check(now, cfg), ([], {}))
    o_find, otan_state = supervised("otan", lambda: otan_check(db, now, state.get("otan", {})),
        ([], {"hourly_ok": None, "eligible_to_close": False}))
    state["module_errors"] = module_errors
    state["otan"] = otan_state
    findings = d_find + s_find + o_find
    rule_counts = collections.Counter(f["rule"] for f in findings)
    active = aggregate(findings)
    metrics = {**d_metrics, **s_metrics}
    actions, queued, human, reopened = [], [], [], []

    today = time.strftime("%Y-%m-%d", time.gmtime(now))
    q_today = state.setdefault("queued", {}).get(today, 0)
    budget = cfg["max_auto_repairs_per_run"]

    # --- active signatures: classify, auto-repair or queue (delay-cost order)
    def delay_cost(item):
        sig, info = item
        base = RULES.get(info["rule"], ("", 50, ""))[1]
        return -(base + min(20, info["count"]))
    for sig, info in sorted(active.items(), key=delay_cost):
        entry = sigs_state.get(sig)
        is_new = entry is None or entry.get("status") == "closed"
        if entry is None:
            entry = {"first": int(now), "recurrence": 0, "response_tier": 1,
                     "job_id": None, "clear_streak": 0}
            sigs_state[sig] = entry
        if entry.get("status") == "closed":
            # recurrence: escalate response tier; tier>=breaker => human
            entry["recurrence"] = entry.get("recurrence", 0) + 1
            entry["response_tier"] = min(3, entry.get("response_tier", 1) + 1)
            entry["job_id"] = None
            actions.append({"action": "recurrence-detected", "sig": sig,
                            "recurrence": entry["recurrence"],
                            "response_tier": entry["response_tier"]})
        entry.update({"last": int(now), "count": info["count"],
                      "rule": info["rule"], "clear_streak": 0,
                      "class": RULES.get(info["rule"], ("unclassified",))[0]})
        cls, base, route = RULES.get(info["rule"], ("unclassified", 50, "queue"))
        tier = entry.get("response_tier", 1)

        if tier >= cfg["circuit_breaker_recurrence"]:
            entry["status"] = "human-circuit-breaker"
            human.append({"sig": sig, "why": "recurrence circuit-breaker: "
                          "root-cause review before another same-route repair"})
            continue

        # safe auto-repair first where allowlisted
        auto_acts, budget = auto_repair(info, cfg, budget)
        if auto_acts:
            actions.extend(auto_acts)
            entry["status"] = "auto-repaired-awaiting-proof"
            continue
        if route == "auto":
            entry["status"] = "open-auto-budget-exhausted"
            continue

        # DONE-PROOF: linked job done but invariant still firing => reopen
        jid = entry.get("job_id")
        if jid:
            st, _ = job_state(db, jid)
            if st == "done":
                if not DRY:
                    rc, out = sh([CQ, "retry", str(jid)])
                else:
                    rc, out = 0, "dry"
                reopened.append({"sig": sig, "job_id": jid, "rc": rc,
                                 "why": "closed without invariant clearing "
                                        "(DONE-PROOF gate)"})
                entry["status"] = "reopened-unproven-closure"
                continue
            if st in OPEN_STATES or st is None:
                # st None: job row not visible yet; never duplicate-queue
                entry["status"] = "repair-queued"
                continue
            entry["job_id"] = None  # failed/superseded: requeue below

        # dedupe: existing coverage job or marker job already open
        linked = None
        for cand in KNOWN_COVERAGE.get(info["rule"], []):
            st, _ = job_state(db, cand)
            if st in OPEN_STATES:
                linked = cand
                break
        if linked is None:
            linked = find_open_job(db, f"[self-audit:{sig}]")
        if linked:
            entry["job_id"] = linked
            entry["status"] = "repair-queued-linked"
            continue

        # queue new repair, rate-capped
        if len(queued) >= cfg["max_new_jobs_per_run"] or \
                q_today + len(queued) >= cfg["max_new_jobs_per_day"]:
            entry["status"] = "open-rate-capped"
            continue
        jid, out = queue_repair(info, entry, tier)
        queued.append({"sig": sig, "job_id": jid, "tier": tier, "out": out})
        if jid:
            entry["job_id"] = jid
        entry["status"] = "repair-queued" if (jid or DRY) else "open-queue-failed"
        if route == "human-prep":
            human.append({"sig": sig, "job_id": jid,
                          "why": "human gate: decision packet queued, "
                                 "action itself needs human"})

    # --- inactive signatures: proof streak toward closure
    resolved = []
    for sig, entry in sigs_state.items():
        if sig in active or entry.get("status") == "closed":
            continue
        entry["clear_streak"] = entry.get("clear_streak", 0) + 1
        if entry["clear_streak"] >= cfg["proof_clear_runs_required"]:
            entry["status"] = "closed"
            entry["closed_at"] = int(now)
            entry["closed_job_id"] = entry.get("job_id")
            resolved.append(sig)
        else:
            entry["status"] = "awaiting-proof"

    # --- weekly full audit (L4), once per ISO week on/after configured day
    lt = time.gmtime(now)
    week = time.strftime("%G-W%V", lt)
    weekly = None
    if state.get("weekly_week") != week and lt.tm_wday == cfg["weekly_audit_weekday"]:
        marker = f"[self-audit:weekly-{week}]"
        if not find_open_job(db, marker) and \
                len(queued) < cfg["max_new_jobs_per_run"]:
            info = {"sig": f"weekly-{week}", "rule": "S2-timer-never-ran",
                    "count": 1, "sample_keys": [week],
                    "evidence": {"cadence": "L4 weekly full-system audit"}}
            # queue with explicit title via queue_repair tier path override:
            if DRY:
                weekly = {"week": week, "dry": True}
            else:
                rc, out = sh([CQ, "add", "--size", "S", "--model", "mid",
                              "--kind", "ops", "--detail",
                              "Weekly L4 full-system audit per CIOS Self-Auditing "
                              "Standard: hosts/security/cost/docs drift, invariant "
                              "catalog review, retire-or-revive list, conformance "
                              "checklist. Diagnostics-first, evidence numbers, "
                              "ranked by delay/risk, solutions queued deduped.",
                              f"WEEKLY FULL AUDIT {marker}"])
                m = re.search(r"#(\d+)", out)
                weekly = {"week": week, "job_id": int(m.group(1)) if m else None}
            state["weekly_week"] = week

    # --- scoreboard + daily digest
    current = update_scoreboard(metrics, rule_counts, now)
    digest = None
    if state.get("digest_date") != today:
        digest = (f"{today} system-manager: findings={sum(rule_counts.values())} "
                  f"rules={len(rule_counts)} new_queued={len(queued)} "
                  f"auto_actions={len(actions)} resolved={len(resolved)} "
                  f"human={len(human)} blocked={metrics.get('blocked_total')} "
                  f"ready_pr={metrics.get('ready_for_pr')} "
                  f"landed_2h={metrics.get('landed_2h')}")
        state["digest_date"] = today
        if not DRY:
            with DIGEST_P.open("a") as fh:
                fh.write(digest + "\n")

    state["queued"][today] = q_today + len([q for q in queued if q["job_id"]])
    # prune old queue counters
    state["queued"] = {k: v for k, v in state["queued"].items() if k >= today[:8] + "01"}
    state["runs"] = state.get("runs", 0) + 1
    state["last_run"] = int(now)
    state["last_rule_counts"] = dict(rule_counts)
    state["last_metrics"] = metrics

    alert = {"updated_at": int(now), "service": "cios-system-manager",
             "findings_by_rule": dict(rule_counts),
             "active_signatures": {s: {"status": e.get("status"),
                                       "count": e.get("count"),
                                       "job_id": e.get("job_id"),
                                       "recurrence": e.get("recurrence", 0),
                                       "tier": e.get("response_tier", 1)}
                                   for s, e in sigs_state.items()
                                   if e.get("status") != "closed"},
             "human_needed": human, "otan": {"hourly_ok": otan_state["hourly_ok"],
                                             "eligible": otan_state["eligible_to_close"]},
             "scoreboard_current": current, "digest": digest}
    entry = {"ts": int(now), "dry": DRY, "findings": dict(rule_counts),
             "active_sigs": sorted(active), "actions": actions,
             "queued": queued, "reopened": reopened, "resolved": resolved,
             "human": human, "weekly": weekly, "metrics": metrics, "module_errors": module_errors}
    if not DRY:
        STATE_P.write_text(json.dumps(state, indent=1))
        ALERT_P.write_text(json.dumps(alert, indent=1))
        with LEDGER_P.open("a") as fh:
            fh.write(json.dumps(entry) + "\n")
    print(json.dumps({k: entry[k] for k in
                      ("ts", "dry", "findings", "queued", "reopened",
                       "resolved", "human", "weekly", "metrics")}, indent=1))
    print(f"actions={len(actions)} active_sigs={len(active)}")
    return 0


def status():
    state = load(STATE_P, {})
    alert = load(ALERT_P, {})
    print(json.dumps({
        "service": "cios-system-manager",
        "kill_switch": KILL_P.exists(),
        "last_run": state.get("last_run"), "runs": state.get("runs"),
        "findings_by_rule": alert.get("findings_by_rule"),
        "active_signatures": len(alert.get("active_signatures", {})),
        "human_needed": alert.get("human_needed"),
        "otan": alert.get("otan"),
        "scoreboard_current": alert.get("scoreboard_current"),
        "state_dir": str(BASE)}, indent=1))
    return 0


def sd_notify(msg):
    addr = os.environ.get("NOTIFY_SOCKET")
    if not addr:
        return
    try:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        if addr.startswith("@"):
            addr = "\0" + addr[1:]
        sock.connect(addr)
        sock.sendall(msg.encode())
        sock.close()
    except Exception:
        pass


def daemon():
    """24/7 mode: internal scheduler, watchdog heartbeat, never exits on
    module failure. systemd Restart=always + WatchdogSec supervise us;
    we supervise modules. State persists in BASE across restarts."""
    interval = int(os.environ.get("CSM_INTERVAL_SEC", "900"))
    stop = threading.Event()
    def heartbeat():
        while not stop.is_set():
            sd_notify("WATCHDOG=1")
            stop.wait(60)
    threading.Thread(target=heartbeat, daemon=True).start()
    sd_notify("READY=1")
    print(f"cios-system-manager daemon up interval={interval}s dir={BASE}", flush=True)
    while True:
        try:
            run_cycle()
        except Exception as e:
            print(f"cycle error (service stays up): {e!r}", flush=True)
            try:
                BASE.mkdir(parents=True, exist_ok=True)
                with LEDGER_P.open("a") as fh:
                    fh.write(json.dumps({"ts": int(time.time()),
                                         "event": "cycle-error",
                                         "error": repr(e)[:300]}) + "\n")
            except Exception:
                pass
        sd_notify("WATCHDOG=1")
        time.sleep(interval)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    sys.exit(status() if cmd == "status" else daemon() if cmd == "daemon" else run_cycle())
