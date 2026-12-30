#!/usr/bin/env python3
"""Job routing for the CIOS queue.

Remotes (Gemini, Groq, OpenRouter, Speka, Cloudflare, Pollinations, …) are
used first, ranked by remaining quota. The local model (Qwen2.5-Coder-3B, backend
`local`, a.k.a. ml2) is appended only as a last-resort fallback after remotes
are exhausted or erroring.

A process may pin a chain with CIOS_BACKEND_CHAIN (the Ubuntu mesh coordinator
uses this to spread jobs across backends). xAI, GitHub Models, and Electron
Hub (phone-verify parked) are never added here.

Easy jobs used to be Cloudflare/local-first and skipped the large remaining
Groq/Gemini/OpenRouter/Speka quotas; that special case is gone.
"""
from __future__ import annotations

import configparser
import json
import os
import time
from pathlib import Path

import cq

EASY_KINDS = {"doc", "test", "test_vectors"}
HOME = Path.home()
MODEL = HOME / "cios" / "bin" / "cios-model"

# Held or broken — never activate from routing.
# xai stays here so the general quota chain never includes it; it is only
# added back for jobs that need a bigger model, in chain_for_job() below
# (Adam, 2026-11-30: xAI/Grok-4 routed ONLY to large-model jobs).
# deepseek/glm are paid + eval-gated: never in the general quota chain.
# GLM is added back only for large jobs after promotion (glm_large_routing).
SKIP_BACKENDS = {"xai", "github", "github-hard", "electronhub", "deepseek", "glm"}


def _xai_burn_mode() -> bool:
    """Adam 2026-12-03: xAI unrestricted, burn to exhaustion. Flag file
    /root/cios/state/xai-burn-mode.json {"all_tiers": true} lifts the
    large-only xAI restriction for every job."""
    try:
        import json as _json
        d = _json.loads(Path("/root/cios/state/xai-burn-mode.json").read_text())
        return bool(d.get("all_tiers"))
    except Exception:
        return False

_XAI_KEY_FILE = Path.home() / ".config" / "cios" / "xai_key"
_QUEUE_CONFIG = Path(os.environ.get("CIOS_QUEUE_CONFIG", HOME / "cios" / "queue" / "config.ini"))


def _model_cfg() -> dict:
    try:
        c = configparser.ConfigParser(interpolation=None)
        c.read(_QUEUE_CONFIG)
        return dict(c["model"]) if c.has_section("model") else {}
    except Exception:
        return {}


def _glm_large_usable() -> bool:
    """GLM may take large jobs only after eval promotion flips both flags."""
    m = _model_cfg()
    if str(m.get("glm_enabled", "false")).strip().lower() != "true":
        return False
    if str(m.get("glm_large_routing", "false")).strip().lower() != "true":
        return False
    key_file = Path(os.path.expanduser(m.get("glm_key_file", "~/.config/cios/glm_key")))
    try:
        return key_file.is_file() and key_file.stat().st_size > 0
    except Exception:
        return False


def _xai_hold() -> bool:
    try:
        d = json.loads(Path("/root/cios/state/xai-burn-mode.json").read_text())
        return bool(d.get("hold"))
    except Exception:
        return False


def _xai_usable() -> bool:
    """xAI key present and not on hold (Adam 2026-12-20: hold until reset)."""
    if _xai_hold():
        return False
    try:
        if not (_XAI_KEY_FILE.is_file() and _XAI_KEY_FILE.stat().st_size > 0):
            return False
        rec = (json.loads(Path("/root/cios/state/model-usage.json").read_text()) or {}).get("xai") or {}
        if rec.get("benched") or float(rec.get("backoff_until") or 0) > time.time():
            return False
        return True
    except Exception:
        return False


def _xai_pacing_allows(job) -> bool:
    """Pacing guard: reserve xAI for top priority when burn pace projects
    exhaustion before the next reset (see xai_pacing.py). Fail-open on
    guard errors so routing never breaks."""
    try:
        import xai_pacing
        return xai_pacing.allow_xai_for(job)
    except Exception:
        return True


def _needs_bigger_model(job) -> bool:
    try:
        return (job.get("min_model") or "tiny") == "large"
    except Exception:
        return False


def is_easy_job(job) -> bool:
    if not job:
        return False
    return (job["size"] == "S"
            and (job["min_model"] or "tiny") == "tiny"
            and (job["kind"] or "") in EASY_KINDS)


def _clean_chain(raw: str, include_local: bool) -> str:
    seen = []
    for part in (raw or "").split(","):
        b = part.strip().lower()
        if not b or (b in SKIP_BACKENDS and not (b == "xai" and _xai_burn_mode())) or b in seen:
            continue
        if b == "local" and not include_local:
            continue
        seen.append(b)
    if include_local and "local" not in seen:
        seen.append("local")
    return ", ".join(seen)


def quota_remote_chain(sh) -> str:
    r = sh([str(MODEL), "--quota-chain"], timeout=20)
    return _clean_chain((r.stdout or "").strip(), include_local=False)


def remotes_have_quota(sh) -> bool:
    return bool(quota_remote_chain(sh))


# Scarce daily caps (gemini 20, pollinations ~5, speka ~20) are reserved
# from doc jobs when a plentiful backend is in the chain (2026-12-26 C2):
# doc dilution burned scarce caps that code/large jobs needed.
SCARCE_BACKENDS = {"gemini", "pollinations", "speka"}
PLENTIFUL_BACKENDS = {"groq", "openrouter", "cloudflare"}


def _per_job_last_file(job) -> Path:
    return HOME / "cios/state" / f"model-last-job-{int(job['id'])}.json"


def chain_for_job(job, sh, purpose="run") -> str:
    """Remotes first (quota-ranked or CIOS_BACKEND_CHAIN), local/ml2 last.

    `purpose` is kept for callers; debug and run now share the same remote-first
    policy so retries also spend external quota before the local Qwen2.5-Coder-3B.
    """
    # Per-call attribution (2026-12-26 C2): name a per-job model-last file;
    # skynet inherits os.environ, cios-model writes it on success, and
    # record_job_outcome reads it instead of the racy global file.
    try:
        _last = _per_job_last_file(job)
        _last.unlink(missing_ok=True)
        os.environ["CIOS_MODEL_LAST_FILE"] = str(_last)
    except Exception:
        pass
    pinned = (os.environ.get("CIOS_BACKEND_CHAIN") or "").strip()
    if pinned:
        # Honor the mesh pin, but still refuse skipped backends and keep
        # local at the end only (or omit it when remotes are present and
        # the pin didn't ask for local).
        want_local = "local" in {p.strip().lower() for p in pinned.split(",")}
        remotes_only = _clean_chain(pinned, include_local=False)
        if remotes_only:
            base = _clean_chain(remotes_only + (", local" if want_local else ""), include_local=want_local)
        else:
            base = "local" if want_local else ""
    else:
        ranked = quota_remote_chain(sh)
        if ranked:
            # Local/ml2 is the fallback after every remote in the ranked chain.
            base = ranked + ", local"
        else:
            base = "local"
    if _xai_burn_mode() and _xai_usable() and _xai_pacing_allows(job):
        parts = [q.strip().lower() for q in base.split(",") if q.strip()]
        base = ", ".join(["xai"] + [q for q in parts if q != "xai"])
    # Large-only paid backends: GLM-5.2 first after its +10pp promotion,
    # then xAI (Grok-4). Every other job never sees either.
    if (job["kind"] or "") in ("doc", "test", "test_vectors"):
        parts = [q.strip().lower() for q in base.split(",") if q.strip()]
        if any(q in PLENTIFUL_BACKENDS for q in parts):
            kept = [q for q in parts if q not in SCARCE_BACKENDS]
            if kept:
                base = ", ".join(kept)
    if _needs_bigger_model(job):
        parts = [q.strip().lower() for q in base.split(",") if q.strip()]
        prefix = []
        if _glm_large_usable():
            prefix.append("glm")
        if _xai_usable() and _xai_pacing_allows(job):
            prefix.append("xai")
        if prefix:
            rest = [q for q in parts if q not in prefix]
            base = ", ".join(prefix + rest)
    return base


def record_job_outcome(job, state, secs, backend, result="", is_kraken=False):
    import scheduler
    done = state == "done"
    value = 0.0
    if done:
        value = 1.0
        if (job["kind"] in ("test", "test_vectors") or "test" in (job["title"] or "").lower()):
            value += 0.5
        if (cq.row_get(job, "milestone") == "KRAKEN") or is_kraken:
            value += 0.5
        if cq.row_get(job, "pr_url") or "squash-merged" in (result or ""):
            value += 0.5
    if not backend:
        # Per-job file first (exact attribution); global file only when
        # fresh, else unknown -- a stale global credit is fiction (C2).
        try:
            backend = (json.loads(_per_job_last_file(job).read_text()) or {}).get("backend") or ""
        except Exception:
            backend = ""
        if not backend:
            try:
                rec = json.loads((HOME / "cios/state/model-last.json").read_text()) or {}
                if time.time() - float(rec.get("ts_epoch") or 0) <= 1800:
                    backend = rec.get("backend") or ""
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
