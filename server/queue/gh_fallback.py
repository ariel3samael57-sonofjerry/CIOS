#!/usr/bin/env python3
"""GitHub read serving-path log + GraphQL secondary-limit REST fallback.

Queue PR/check reads are REST-only today (api.github.com). This module:
- logs which path served each read-only lookup (graphql/rest) as JSONL,
- detects GitHub secondary rate-limit responses,
- provides graphql_or_rest(): on a GraphQL secondary-limit response, serve
  the same read via REST and log it; if REST is also limited, surface the
  limit (respecting retry-after) instead of retrying harder.
Read-only only. Landing rules / required checks are untouched.
"""
from __future__ import annotations
import json, os, time
from pathlib import Path

LOG_PATH = Path(os.environ.get("CIOS_GH_CHECK_LOG", "/root/cios/state/gh-check-path.jsonl"))
LIMIT_STATE = Path(os.environ.get("CIOS_GH_LIMIT_STATE", "/root/cios/state/gh-secondary-limit.json"))

def is_secondary_limit(code, payload=None, headers=None):
    if code not in (403, 429):
        return False
    msg = ""
    if isinstance(payload, dict):
        msg = str(payload.get("message") or "").lower()
    if "secondary rate limit" in msg or "abuse" in msg:
        return True
    # 429 is always a rate limit; 403 with retry-after and no remaining quota
    if code == 429:
        return True
    h = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
    return "retry-after" in h and h.get("x-ratelimit-remaining") == "0"

def retry_after_seconds(headers=None, payload=None, default=60):
    h = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
    try:
        return max(1, int(h.get("retry-after") or default))
    except ValueError:
        return default

def log_serving(serving, method, path, code, note=""):
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "serving": serving, "method": method, "path": str(path)[:200],
           "code": code, "note": note}
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        if LOG_PATH.exists() and LOG_PATH.stat().st_size > 1_000_000:
            LOG_PATH.write_text("")
        with LOG_PATH.open("a") as f:
            f.write(json.dumps(rec) + "\n")
    except OSError:
        pass
    return rec

def note_limit(serving, retry_after):
    try:
        LIMIT_STATE.parent.mkdir(parents=True, exist_ok=True)
        LIMIT_STATE.write_text(json.dumps(
            {"serving": serving, "retry_after": retry_after,
             "until": time.time() + retry_after}))
    except OSError:
        pass

def graphql_or_rest(graphql_fn, rest_fn, label):
    """graphql_fn/rest_fn: () -> (code, payload[, headers]). Read-only."""
    out = graphql_fn()
    code, payload = out[0], out[1] if len(out) > 1 else {}
    headers = out[2] if len(out) > 2 else None
    if not is_secondary_limit(code, payload, headers):
        log_serving("graphql", "GET", label, code)
        return code, payload, "graphql"
    ra = retry_after_seconds(headers, payload)
    log_serving("graphql", "GET", label, code, f"secondary-limit retry-after={ra}s -> rest")
    note_limit("graphql", ra)
    out = rest_fn()
    code, payload = out[0], out[1] if len(out) > 1 else {}
    headers = out[2] if len(out) > 2 else None
    if is_secondary_limit(code, payload, headers):
        ra = retry_after_seconds(headers, payload)
        log_serving("rest", "GET", label, code, f"secondary-limit retry-after={ra}s backoff")
        note_limit("rest", ra)
        return code, payload, "rest-limited"
    log_serving("rest", "GET", label, code, "fallback from graphql secondary-limit")
    return code, payload, "rest"
