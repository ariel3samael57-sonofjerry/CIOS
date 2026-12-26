#!/usr/bin/env python3
"""Non-LLM chores the dev cycle can run when remotes are in backoff
or CPU is below the 25% low watermark. Kept light for the t3.micro.
Never touches keys, wallets, trading, or merge rules.
"""
from __future__ import annotations

import os
import re
import subprocess
import time
from pathlib import Path

HOME = Path.home()
STATE = HOME / "cios" / "state"
INFRA_ONLY = re.compile(
    r"all backends failed|remotes at cap|HTTP 4(03|13|29)|HTTP 50[234]|"
    r"429 backoff|timed? ?out|timeout|chain time budget|daily cap|backing off|"
    r"failed to persist|database is locked|rev-parse verify failed|"
    r"persisted .* is .* expected",
    re.I,
)
HARD_FAIL = re.compile(r"unusable model output|host gate|patch does not apply|Junk:|corrupt patch", re.I)


def rate_limit_only(result: str) -> bool:
    if not result or not INFRA_ONLY.search(result):
        return False
    if HARD_FAIL.search(result) and "all backends failed" not in result:
        return False
    return True


def requeue_rate_limit_jobs(c, cq, log) -> int:
    n = 0
    for row in c.execute("SELECT id,state,result,next_try_at FROM jobs WHERE state IN ('failed', 'pending', 'needs-review') AND result IS NOT NULL"):
        if not rate_limit_only(row["result"] or ""):
            continue
        nxt = row["next_try_at"]
        if nxt is not None and float(nxt) > time.time():
            continue  # parked (spin/flap guard) — respect the park
        if row["state"] == "pending" and nxt is not None and float(nxt) <= time.time():
            continue
        cq.set_state(c, row["id"], "pending",
                     result="requeued: rate-limit/infra only",
                     next_try_at=time.time() + 1800)
        n += 1
    if n:
        c.commit()
        log("chore: requeued %d rate-limit-only job(s)" % n)
    return n


def job_difficulty(job) -> int:
    ranks = {"tiny": 0, "mid": 1, "large": 2}
    d = ranks.get((job["min_model"] or "tiny"), 0)
    size = (job["size"] or "S").upper()
    if size == "M":
        d += 1
    elif size in ("L", "XL"):
        d += 2
    try:
        if int(job["attempts"] or 0) >= 2:
            d += 1
    except Exception:
        pass
    title = (job["title"] or "")
    if "[tiny-ok]" in title or "[tiny]" in title:
        d = min(d, 0)
    return d


def job_fits_available(job, remotes_ok: bool, available_tier: str) -> bool:
    ranks = {"tiny": 0, "mid": 1, "large": 2}
    need = ranks.get(job["min_model"] or "tiny", 0)
    have = ranks.get(available_tier or "tiny", 0)
    if "[tiny-ok]" in (job["title"] or ""):
        need = min(need, 0 if not remotes_ok else need)
    if need > have:
        return False
    if need >= 1 and not remotes_ok:
        return False
    return True


def rank_ready(jobs, remotes_ok: bool, available_tier: str) -> list:
    fit = [j for j in jobs if job_fits_available(j, remotes_ok, available_tier)]
    # Claim order is primary (C1 2026-12-26): priority DESC, morder ASC.
    # Difficulty only breaks ties within the same priority+morder --
    # sorting by difficulty alone silently discarded priority entirely.
    reverse = bool(remotes_ok and available_tier in ("mid", "large"))

    def _get(j, k, d=0):
        try:
            v = j.get(k, d) if isinstance(j, dict) else j[k]
        except Exception:
            v = d
        return d if v is None else v

    def _key(j):
        diff = job_difficulty(j)
        return (-int(_get(j, "priority", 0) or 0),
                int(_get(j, "morder", 999)),
                -diff if reverse else diff,
                j["id"])

    fit.sort(key=_key)
    return fit


def _recent(stamp_name: str, min_age_sec: int) -> bool:
    p = STATE / stamp_name
    try:
        return p.is_file() and (time.time() - p.stat().st_mtime) < min_age_sec
    except Exception:
        return False


def _touch(stamp_name: str) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    p = STATE / stamp_name
    p.write_text(str(int(time.time())) + "\n")
    try:
        p.chmod(0o600)
    except Exception:
        pass


def run_compileall(log) -> bool:
    r = subprocess.run(
        ["nice", "-n", "15", "python3", "-m", "compileall", "-q",
         str(HOME / "cios/bin"), str(HOME / "cios/queue")],
        capture_output=True, text=True, timeout=90,
    )
    log("chore: compileall rc=%s" % r.returncode)
    return r.returncode == 0


def run_tests(log) -> bool:
    if _recent("chore-tests.stamp", 3 * 3600):
        log("chore: tests skipped (ran recently)")
        return False
    env = dict(os.environ)
    r = subprocess.run(
        ["nice", "-n", "15", "python3", "-m", "pytest", "-q", "-p", "no:cacheprovider",
         str(HOME / "cios/tests")],
        capture_output=True, text=True, timeout=240, cwd=str(HOME / "cios/tests"), env=env,
    )
    _touch("chore-tests.stamp")
    tail = " ".join((r.stdout or r.stderr or "").splitlines()[-2:])[:200]
    log("chore: tests rc=%s %s" % (r.returncode, tail))
    return r.returncode == 0


def run_docs_index(log) -> bool:
    kb = HOME / "cios/knowledge"
    out = kb / "export" / "docs-index.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    roots = [HOME / "cios/knowledge", HOME / "cios/repo/docs", HOME / "cios/out"]
    lines = []
    for root in roots:
        if not root.is_dir():
            continue
        for p in sorted(root.rglob("*.md")):
            try:
                if p.stat().st_size > 2_000_000:
                    continue
                lines.append(f"{p.relative_to(HOME / 'cios')} {p.stat().st_size}")
            except Exception:
                continue
            if len(lines) >= 400:
                break
    out.write_text("\n".join(lines) + ("\n" if lines else ""))
    log("chore: docs-index %d entries" % len(lines))
    return True


def pick_chore(prefer: str | None = None) -> str:
    if prefer in ("requeue", "compileall", "tests", "docs-index"):
        return prefer
    if not _recent("chore-compile.stamp", 1800):
        return "compileall"
    if not _recent("chore-docs.stamp", 3600):
        return "docs-index"
    if not _recent("chore-tests.stamp", 3 * 3600):
        return "tests"
    return "compileall"


def run_chore(name, log, c=None, cq=None) -> bool:
    try:
        if name == "requeue" and c is not None and cq is not None:
            requeue_rate_limit_jobs(c, cq, log)
            return True
        if name == "compileall":
            ok = run_compileall(log)
            _touch("chore-compile.stamp")
            return ok
        if name == "tests":
            return run_tests(log)
        if name == "docs-index":
            ok = run_docs_index(log)
            _touch("chore-docs.stamp")
            return ok
    except Exception as e:
        log("chore: %s failed: %s" % (name, type(e).__name__))
        return False
    return False
