#!/usr/bin/env python3
"""Job routing: easy jobs local-first; mid/hard and hard debug use remotes
ranked by remaining daily quota. Outcome logging lives in scheduler.py.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

EASY_KINDS = {"doc", "test", "test_vectors"}
HOME = Path.home()
MODEL = HOME / "cios" / "bin" / "cios-model"


def is_easy_job(job) -> bool:
    if not job:
        return False
    return (job["size"] == "S"
            and (job["min_model"] or "tiny") == "tiny"
            and (job["kind"] or "") in EASY_KINDS)


def quota_remote_chain(sh) -> str:
    r = sh([str(MODEL), "--quota-chain"], timeout=20)
    return (r.stdout or "").strip()


def remotes_have_quota(sh) -> bool:
    return bool(quota_remote_chain(sh))


def chain_for_job(job, sh, purpose="run") -> str:
    ranked = quota_remote_chain(sh)
    # Cloudflare Workers AI is fast and free up to the daily neurons, so easy
    # jobs try it before the slow local model (2026-11-17).
    # Easy jobs: cloudflare, then electronhub (free daily Neutrinos), then
    # pollinations (finite pollen wallet), then local (2026-11-17).
    fast = [b for b in ("cloudflare", "electronhub", "pollinations") if b in [x.strip() for x in ranked.split(",")]]
    rest = ", ".join(b.strip() for b in ranked.split(",") if b.strip() and b.strip() not in fast)
    cf = "".join(b + ", " for b in fast)
    if purpose == "debug":
        if is_easy_job(job):
            return cf + "local" + (", " + rest if rest else "")
        return ranked
    if is_easy_job(job):
        return cf + "local"
    return ranked


def record_job_outcome(job, state, secs, backend, result="", is_kraken=False):
    import scheduler
    done = state == "done"
    value = 0.0
    if done:
        value = 1.0
        if (job["kind"] in ("test", "test_vectors") or "test" in (job["title"] or "").lower()):
            value += 0.5
        if (job.get("milestone") == "KRAKEN") or is_kraken:
            value += 0.5
        if job.get("pr_url") or "squash-merged" in (result or ""):
            value += 0.5
    if not backend:
        try:
            backend = (json.loads((HOME / "cios/state/model-last.json").read_text()) or {}).get("backend") or ""
        except Exception:
            backend = ""
    scheduler.log_outcome({
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ts_epoch": time.time(),
        "id": job["id"], "kind": job["kind"], "size": job["size"],
        "milestone": job["milestone"], "backend": backend or "unknown",
        "secs": int(secs or 0), "retries": job["attempts"] or 0,
        "state": state, "success": done, "tokens": 0, "value": value,
    })


def available_tier(sh, remote_tier="mid") -> tuple[bool, str]:
    """Whether any remote is usable right now, and the tier cios-model reports."""
    ranked = quota_remote_chain(sh)
    remotes_ok = bool(ranked)
    try:
        t = (sh([str(MODEL), "--tier"], timeout=20).stdout or "").strip() or "tiny"
    except Exception:
        t = "tiny"
    if not remotes_ok:
        t = "tiny"
    return remotes_ok, t
