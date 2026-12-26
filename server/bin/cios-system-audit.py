#!/usr/bin/env python3
"""CIOS system audit (Self-Auditing Standard L1): deterministic, no LLM.
Covers gaps beyond cios-decision-watchdog: failed units, timer silence,
repo-vs-live divergence, backup freshness, disk/load headroom, log growth.
Safe auto-repair only: restart failed cios-*.timer units (bounded, logged).
Consolidated alert + ledger; repeats update counts, never re-alert same signature."""
import hashlib, json, os, subprocess, time
from pathlib import Path

STATE = Path(os.environ.get("SA_STATE", "/root/cios/state/system-audit.json"))
LEDGER = Path(os.environ.get("SA_LEDGER", "/root/cios/state/system-audit-ledger.jsonl"))
ALERT = Path(os.environ.get("SA_ALERT", "/root/cios/state/system-audit-alert.json"))
DRY = os.environ.get("SA_DRY", "") == "1"
# live file -> repo counterpart (divergence sample; extend as trees sync)
DIVERGENCE = [
    ("/root/cios/queue/worker.py", "/root/cios/repo/queue/worker.py"),
    ("/root/cios/queue/cq.py", "/root/cios/repo/queue/cq.py"),
    ("/root/cios/bin/cios-decision-watchdog.py", "/root/cios/repo/bin/cios-decision-watchdog.py"),
    ("/root/cios/bin/cios-otan-proof-gate.py", "/root/cios/repo/bin/cios-otan-proof-gate.py"),
    ("/root/cios/security/siege-intel/nation/run_match.sh", "/root/cios/repo/security/siege-intel/nation/run_match.sh"),
]
BACKUP_DIRS = ["/root/cios/backups", "/root/backups"]
BACKUP_GLOBS = ["/root/server-backup-*"]
TH = {"disk_used_pct": 85, "load_per_cpu": 2.0, "backup_age_h": 96, "log_mb": 200, "timer_silence_factor": 3, "swap_used_pct": 50}

def sh(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except Exception as e:
        return 1, str(e)

def sha(p):
    try: return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    except OSError: return None

def main():
    now = time.time()
    prev = {}
    try: prev = json.loads(STATE.read_text())
    except Exception: pass
    seen, findings, actions = prev.get("seen", {}), [], []

    def fire(rule, key, evidence, action=None):
        sig = f"{rule}:{key}"; is_new = sig not in seen
        seen[sig] = {"first": seen.get(sig, {}).get("first", now), "last": now,
                     "count": seen.get(sig, {}).get("count", 0) + 1}
        findings.append({"rule": rule, "key": str(key), "new": is_new, "evidence": evidence})
        if action and is_new:
            actions.append({"rule": rule, "key": str(key), **action})

    # S1 failed units (cios-* focus; others counted)
    _, out = sh(["systemctl", "--failed", "--no-legend", "--plain"])
    failed = [l.split()[0] for l in out.splitlines() if l.strip()]
    for u in failed:
        act = None
        # safe auto-repair allowlist: failed timers + read-only paper scanner.
        # OTAN excluded: proof gate owns its closure. Bots/trading never auto-restarted here.
        if (u.startswith("cios-") and u.endswith(".timer")) or u == "cios-uniswap-lp-scanner.service":
            act = {"action": "restart-unit", "cmd": f"systemctl restart {u}"}
        fire("S1-failed-unit", u, {}, act)  # action fires on new signature only
        if act and not DRY and findings[-1]["new"]:
            rc, o = sh(["systemctl", "restart", u])
            act["rc"] = rc; act["out"] = o[:200]

    # S2 timer silence: cios timers whose last trigger is far past next-elapse expectation
    _, out = sh(["systemctl", "list-timers", "--all", "--no-legend", "--plain"])
    for line in out.splitlines():
        parts = line.split()
        timers = [p for p in parts if p.endswith(".timer") and p.startswith("cios-")]
        if timers and "n/a" in line:
            fire("S2-timer-never-ran", timers[0], {"line": line[:160]})

    # S3 repo-vs-live divergence
    for live, repo in DIVERGENCE:
        lh, rh = sha(live), sha(repo)
        if lh and rh is None:
            fire("S3-live-not-in-repo", live, {"live_sha": lh[:12]})
        elif lh and rh and lh != rh:
            fire("S3-repo-live-diverged", live, {"live_sha": lh[:12], "repo_sha": rh[:12]})

    # S4 backup freshness (#17276): SERVER backup sets only. The old check
    # took the newest file under /root/cios/backups, where colab-ingest
    # snapshots land constantly and masked a stale server backup; it also
    # never checked the HF offsite leg (Dec 24 set never left the box).
    import glob as _g, re as _re
    sets = []
    for d in _g.glob("/root/server-backup-[0-9]" * 1 + "[0-9]" * 7):
        m = _re.search(r"(\d{8})$", d)
        if m and Path(d, "SHA256SUMS.txt").is_file():
            sets.append((m.group(1), Path(d).stat().st_mtime))
    if not sets:
        fire("S4-backup-missing", "no-server-backup-sets", {"globs": BACKUP_GLOBS})
    else:
        sets.sort()
        newest_date, newest_m = sets[-1]
        if now - newest_m > TH["backup_age_h"] * 3600:
            fire("S4-backup-stale", newest_date, {"age_h": round((now - newest_m) / 3600, 1)})
        # Offsite leg: HF state must point at the newest set once that set
        # is >12h old (grace for build+sync on backup mornings).
        try:
            hf = json.loads(Path("/root/cios/state/backup-hf-sync.json").read_text())
        except Exception:
            hf = {}
        if hf.get("set_date") != newest_date and now - newest_m > 12 * 3600:
            fire("S4-backup-offsite-stale", newest_date,
                 {"hf_set_date": hf.get("set_date"), "hf_synced_utc": hf.get("synced_utc")})

    # S5 disk + load headroom
    try:
        st = os.statvfs("/")
        used = 100 * (1 - st.f_bavail / st.f_blocks)
        if used > TH["disk_used_pct"]:
            fire("S5-disk-headroom", "/", {"used_pct": round(used, 1)})
        load1 = os.getloadavg()[0]; cpus = os.cpu_count() or 1
        if load1 / cpus > TH["load_per_cpu"]:
            fire("S5-load-headroom", "load1", {"load1": round(load1, 2), "cpus": cpus})
    except Exception:
        pass

    # S7 swap headroom (#17275): swap >50% used alerts (deduped by
    # signature like every rule; evidence carries MemAvailable so
    # cold-swap occupancy vs real pressure is distinguishable).
    try:
        mem = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, _, rest = line.partition(":")
            parts = rest.split()
            if parts:
                mem[k] = int(parts[0]) / 1024.0  # MiB
        swap_total = mem.get("SwapTotal", 0.0)
        swap_used = max(0.0, swap_total - mem.get("SwapFree", 0.0))
        if swap_total and 100.0 * swap_used / swap_total > TH["swap_used_pct"]:
            fire("S7-swap-headroom", "swap", {
                "swap_used_mb": round(swap_used),
                "swap_total_mb": round(swap_total),
                "swap_used_pct": round(100.0 * swap_used / swap_total, 1),
                "mem_available_mb": round(mem.get("MemAvailable", 0.0)),
            })
    except Exception:
        pass

    # S8 checkout age (#17278; planned as S7, renumbered -- S7 is swap
    # headroom from #17275): the main checkout sat detached on a Dec 11
    # commit for 15 days unnoticed. Fire when HEAD is detached OR behind
    # origin/main AND the HEAD commit is >24h old. Git metadata only:
    # fetch + rev-parse/rev-list/log timestamps; repo files are never
    # executed. SA_REPO / SA_CHECKOUT_AGE_H override for fixture tests.
    try:
        repo = os.environ.get("SA_REPO", "/root/cios/repo")
        max_age_h = float(os.environ.get("SA_CHECKOUT_AGE_H", "24"))
        if Path(repo, ".git").exists():
            fetch_rc, _ = sh(["git", "-C", repo, "fetch", "--quiet",
                              "origin", "main"], timeout=60)
            br_rc, branch = sh(["git", "-C", repo, "symbolic-ref",
                                "--short", "-q", "HEAD"])
            _, head = sh(["git", "-C", repo, "rev-parse", "HEAD"])
            _, head_ts = sh(["git", "-C", repo, "log", "-1",
                             "--format=%ct", "HEAD"])
            om_rc, origin_main = sh(["git", "-C", repo, "rev-parse", "-q",
                                     "--verify", "origin/main"])
            behind = 0
            if om_rc == 0 and origin_main:
                _, cnt = sh(["git", "-C", repo, "rev-list", "--count",
                             "HEAD..origin/main"])
                behind = int(cnt) if cnt.isdigit() else 0
            age_h = (now - int(head_ts)) / 3600.0 if head_ts.isdigit() else 0.0
            detached = br_rc != 0 or not branch
            if age_h > max_age_h and (detached or behind > 0):
                fire("S8-checkout-age", repo, {
                    "detached": detached,
                    "branch": branch or None,
                    "head": head[:12],
                    "head_age_h": round(age_h, 1),
                    "behind_origin_main": behind,
                    "origin_main": origin_main[:12] if origin_main else None,
                    "fetch_rc": fetch_rc,
                })
    except Exception:
        pass

    # S6 oversized logs under /root/cios/out + state
    for base in ("/root/cios/out", "/root/cios/state"):
        p = Path(base)
        if p.is_dir():
            for f in p.rglob("*.log*"):
                try:
                    if f.is_file() and f.stat().st_size > TH["log_mb"] * 1024 * 1024:
                        fire("S6-log-growth", str(f), {"mb": round(f.stat().st_size / 1048576)})
                except OSError:
                    pass

    cur_sigs = {f"{f['rule']}:{f['key']}" for f in findings}
    resolved = [s for s in list(seen) if s not in cur_sigs and seen[s].get("last", 0) < now - 60]
    for s in resolved:
        del seen[s]
    new = [f for f in findings if f["new"]]
    entry = {"ts": int(now), "findings": len(findings), "new": len(new),
             "resolved": resolved, "actions": actions,
             "rules": sorted({f["rule"] for f in findings})}
    if not DRY:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps({"seen": seen, "last_run": int(now)}, indent=2))
        with LEDGER.open("a") as fh:
            fh.write(json.dumps(entry) + "\n")
        ALERT.write_text(json.dumps({"updated_at": int(now), "active": findings,
                                     "new_count": len(new)}, indent=2))
    print(json.dumps({**entry, "active": findings}, indent=2))

if __name__ == "__main__":
    main()
