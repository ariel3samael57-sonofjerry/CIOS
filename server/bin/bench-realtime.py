#!/usr/bin/env python3
"""Offline end-to-end timing for cios-agent reply paths. Does not post to Telegram."""
from __future__ import annotations
import importlib.machinery
import importlib.util
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("TZ", "America/New_York")
HERE = Path("/root/cios/bin")
sys.path.insert(0, str(HERE))

def load_agent():
    path = HERE / "cios-agent"
    loader = importlib.machinery.SourceFileLoader("cios_agent_bench", str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod

ag = load_agent()

# Clear status cache so first status is a cold collect.
with ag._STATUS_CACHE_LOCK:
    ag._STATUS_CACHE["text"] = ""
    ag._STATUS_CACHE["t"] = 0

def timed(label, fn):
    t0 = time.perf_counter()
    try:
        result = fn()
        ok = True
        err = ""
    except Exception as e:
        result = None
        ok = False
        err = str(e)
    dt = time.perf_counter() - t0
    preview = ""
    if result is not None:
        if isinstance(result, dict):
            preview = (result.get("text") or result.get("kind") or str(result))[:120]
        else:
            preview = str(result)[:120]
    print(f"{label}: {dt:.3f}s ok={ok} {err} :: {preview.replace(chr(10), ' / ')}")
    return dt, ok, result

print("cios-agent offline benchmark (no channel posts)")
print("WRITER_TIMEOUT", ag.WRITER_TIMEOUT, "CTX", ag.WRITER_CTX, "STALE", ag.WRITER_STALE_SECS)

# Status — cold then cached
s1 = timed("status cold (collect_status force)", lambda: ag.collect_status(force=True))
s2 = timed("status cached (collect_status)", lambda: ag.collect_status())
s3 = timed("status plan+parse 'check status'", lambda: ag.plan_action(ag.parse_command("check status")))

# GPU question
g1 = timed("gpu collect_gpu_status", lambda: ag.collect_gpu_status())
g2 = timed("gpu plan+parse 'How many GPU are running?'", lambda: ag.plan_action(ag.parse_command("How many GPU are running?")))

# Greeting / general NL short-circuit
n1 = timed("greeting plan+parse 'hello'", lambda: ag.plan_action(ag.parse_command("hello")))

# General NL that used to fall through to the writer. Do not send Telegram.
# If the live writer lock is busy, report that rather than waiting on a second model.
def general_nl():
    text = "Can you give me a short rundown of how the mesh picks a backend?"
    action = ag.parse_command(text)
    # This should now be local (status/mesh/web or unknown). Time the planned reply path
    # but skip a live llama run if the writer is busy so we don't stall the bot.
    if action.get("kind") in {"unknown", "chat"} and ag.writer_is_busy():
        return {"kind": action.get("kind"), "text": "SKIPPED writer busy", "busy": True}
    plan = ag.plan_action(action) if action.get("kind") not in {"unknown", "chat"} else None
    if plan is None:
        # unknown would have called interpret_nl in handle_message; do not double-run llama
        # against the live lock after restart unless it's free. Measure parse only + note.
        return {"kind": action.get("kind"), "text": "parse-only (no live writer invoke in bench)", "parse": action}
    return plan

n2 = timed("general NL parse/plan (no channel post)", general_nl)

print("SUMMARY_SEC", {
    "status_cold": round(s1[0], 3),
    "status_cached": round(s2[0], 3),
    "status_plan": round(s3[0], 3),
    "gpu_collect": round(g1[0], 3),
    "gpu_plan": round(g2[0], 3),
    "greeting": round(n1[0], 3),
    "general_nl": round(n2[0], 3),
})
