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
    if purpose == "debug":
        if is_easy_job(job):
            return ("local, " + ranked) if ranked else "local"
        return ranked
    if is_easy_job(job):
        return "local"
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
