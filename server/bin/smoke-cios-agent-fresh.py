#!/usr/bin/env python3
"""Local smoke tests for cios-agent freshness. No Telegram, no writes to queue/paper."""
from __future__ import annotations

import importlib.machinery
import importlib.util
import os
import sys
from pathlib import Path

CIOS = Path("/root/cios")
os.environ["CIOS"] = str(CIOS)
os.environ["STATE"] = str(CIOS / "state")
os.environ["OUT"] = str(CIOS / "out")
os.environ["LOCKDIR"] = str(CIOS / "state" / "locks")
os.environ["TZ"] = "America/New_York"
os.environ["CIOS_AGENT_NO_REMOTE"] = "1"
# Do not require telegram.env for these function calls.

sys.path.insert(0, str(CIOS / "bin"))
loader = importlib.machinery.SourceFileLoader("cios_agent", str(CIOS / "bin" / "cios-agent"))
spec = importlib.util.spec_from_loader(loader.name, loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)

from cios_agent_skills.context import _state_excerpt, is_stale_canned_reply
from cios_agent_skills.workers import format_live_snapshot
from cios_agent_skills import boardkeep

failures = []

def check(name, cond, detail=""):
    if cond:
        print(f"PASS {name}")
    else:
        print(f"FAIL {name} {detail}")
        failures.append(name)

print("===== (a) parse / live snapshot / status / board =====")
status_q = "Check the message board for updates"
print("parse status:", mod.parse_command("status"))
print("parse board:", mod.parse_command(status_q))
check("board-intent", mod.parse_command(status_q)["kind"] == "board")
check("status-intent", mod.parse_command("status")["kind"] == "status")

snap = format_live_snapshot(force=True)
print("--- live snapshot ---")
print(snap)
print("---")
check("snap-queue", "Queue:" in snap or "pending" in snap.lower())
check("snap-backoff-clear", "backoff clear" in snap.lower() or "fail_streak 0" in snap)
check("snap-no-sqlite-blocker", not is_stale_canned_reply(snap) and "blocking the queue" not in snap.lower())
check("snap-colab", "verified replies" in snap.lower() or "Colab coder:" in snap)

status = mod.collect_status(force=True)
print("--- collect_status (truncated) ---")
# print but cap
print("\n".join(status.splitlines()[:60]))
print("---")
low = status.lower()
check("status-has-queue", "pending" in low or "dev queue" in low)
check("status-colab", "colab coder:" in low or "verified replies" in low)
check("status-backoff", "backoff" in low or "fail_streak" in low)
check("status-not-stale-bluf", not is_stale_canned_reply(status))

excerpt = _state_excerpt(800)
print("--- STATE excerpt ---")
print(excerpt)
print("---")
check("excerpt-has-2125", "21:25 ET" in excerpt or "116/116" in excerpt or "sqlite3.Row bug fixed" in excerpt or "queue unblocked" in excerpt.lower())
check("excerpt-not-tail-1255", "12:55 ET" not in excerpt)

digest = boardkeep._safe_digest(CIOS)
check("digest-live", "Live snapshot" in digest or "verified replies" in digest.lower())
check("digest-not-stale-bluf", not is_stale_canned_reply(digest))

print("===== (b) Kraken bot stats =====")
print("parse kraken:", mod.parse_command("Kraken bot stats"))
check("paper-intent", mod.parse_command("Kraken bot stats")["kind"] == "paper")
check("jobs-not-stolen", mod.parse_command("show pending krakenbot jobs")["kind"] == "list-jobs")
plan = mod.plan_action({"kind": "paper"})
recap = plan.get("text") or ""
print("--- paper recap ---")
print(recap)
print("---")
check("paper-mode", plan.get("mode") == "reply")
check("paper-only", "paper only" in recap.lower() or "paper-only" in recap.lower())
check("paper-no-order-id", "cl_ord_id" not in recap and "KAI-" not in recap)
check("paper-has-numbers", any(tok in recap.lower() for tok in ("equity", "trades", "incumbent", "cash", "win")))
if "no fresh EC2 paper snapshot" in recap:
    print("NOTE: paper snapshot not on Ubuntu yet; recap used fallback sources.")

print("===== summary =====")
if failures:
    print("FAILED:", ", ".join(failures))
    sys.exit(1)
print("ALL SMOKE CHECKS PASSED")
