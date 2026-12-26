#!/usr/bin/env python3
"""Tests for Telegram approval triage (Adam, 2026-12-03).

Run: python3 /root/cios/bin/test_tg_approval_triage.py
Live critical send (real Telegram message to Adam, TEST-labeled):
  TRIAGE_LIVE_TEST=1 python3 /root/cios/bin/test_tg_approval_triage.py
"""
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, "/root/cios/bin")
from cios_agent_skills import triage

FAIL = []


def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" :: {extra}" if extra and not cond else ""))
    if not cond:
        FAIL.append(name)


# ---------- unit: classification ----------
c = triage.classify
check("uptime routine", c("uptime", "uptime")["verdict"] == "routine")
check("apt-update routine", c("apt-update", "apt-get update")["verdict"] == "routine")
check("queue add clean routine",
      c("job", "/root/cios/bin/cq add 'Write docs for X'", "Queue job: Write docs for X")["verdict"] == "routine")
check("queue add delete-word critical",
      c("job", "/root/cios/bin/cq add 'Delete old logs'", "Queue job: Delete old logs")["category"] == "delete")
check("queue add cost research critical-money",
      c("job", "/root/cios/bin/cq add 'GPU cost analysis'", "Queue job: GPU cost analysis")["category"] == "money")
check("admin critical unsure", c("admin", "echo hi")["verdict"] == "critical")
check("install critical", c("install", "apt-get install -y htop")["verdict"] == "critical")
check("rerun report routine",
      c("rerun", "/root/cios/bin/cios-scheduler run daily-summary")["verdict"] == "routine")
check("rerun backup critical",
      c("rerun", "/root/cios/bin/cios-scheduler run daily-server-backup")["verdict"] == "critical")
check("restart critical", c("restart", "systemctl restart cios-foo.service")["verdict"] == "critical")
check("deny paperguard", c("admin", "sed -i s/x/y/ paper_guard.py")["verdict"] == "refuse")
check("deny merge", c("admin", "gh pr merge 123")["verdict"] == "refuse")
check("deny live enable", c("admin", "LIVE_TRADING=true ./run")["verdict"] == "refuse")
check("deny wallet", c("job", "/root/cios/bin/cq add 'wallet signer'", "Queue job: wallet signer")["verdict"] == "refuse")
check("deny spend $", c("job", "/root/cios/bin/cq add 'spend $50 on GPU'", "Queue job: spend $50 on GPU")["verdict"] == "refuse")
check("deny covenant change",
      c("job", "/root/cios/bin/cq add 'amend the covenant'", "Queue job: amend the covenant")["verdict"] == "refuse")
check("deny secret read", c("admin", "cat the api key file")["verdict"] == "refuse")
check("live trading mention critical not refuse",
      c("job", "/root/cios/bin/cq add 'study live trading risks'", "Queue job: study live trading risks")["verdict"] == "critical")

# ---------- unit: routing / dedupe / fallback / reraise (isolated state) ----------
tmp = Path(tempfile.mkdtemp(prefix="triage-test-"))
triage.STATE_DIR = tmp
triage.STATE_FILE = tmp / "triage-state.json"
triage.LOG_FILE = tmp / "triage-log.jsonl"
triage.APPROVERS_FILE = tmp / "approvers.json"
triage.CONFIG_FILE = tmp / "triage-config.json"

r = triage.route("uptime", "uptime", "Show host uptime")
check("route routine approver muse", r["verdict"] == "routine" and r["approver"] == "muse")
triage.record(r["fingerprint"], verdict="routine", category="read-only",
              status="executed-routine", approver="muse", rc=0)
r2 = triage.route("uptime", "uptime", "Show host uptime")
check("dedupe prior found", r2.get("prior") is not None and r2["prior"]["status"] == "executed-routine")

# fallback: both approvers unavailable
triage.set_approver("muse", False, "test")
triage.set_approver("grok", False, "test")
rf = triage.route("apt-update", "apt-get update", "Refresh apt lists")
check("fallback routine -> adam", rf["verdict"] == "routine" and rf["approver"] is None and rf["fallback"] is True)
rc = triage.route("admin", "echo fallback-critical", "test")
check("fallback critical -> adam", rc["verdict"] == "critical" and rc["fallback"] is True)
triage.set_approver("muse", True, "restored")
triage.set_approver("grok", True, "restored")

# reraise: stale pending critical re-raised once, never approved
triage.record("fp-reraise", verdict="critical", category="delete", status="pending-critical",
              token="tok-reraise", created=time.time() - 7 * 3600,
              summary="[TEST] delete simulation", command="echo x")
sent = []
n = triage.maybe_reraise(sent.append)
check("reraise sends once", n == 1 and len(sent) == 1 and "waiting on your decision" in sent[0])
n2 = triage.maybe_reraise(sent.append)
check("reraise not repeated", n2 == 0)
rec = triage.mark_decided("tok-reraise", "no")
check("mark_decided by token", rec is not None and rec["status"] == "decided-no" and rec["decided_by"] == "adam")
check("log written", triage.LOG_FILE.is_file() and triage.LOG_FILE.stat().st_size > 0)

# ---------- integration: real handle_message with fake Telegram ----------
spec = importlib.util.spec_from_loader(
    "cios_agent", importlib.machinery.SourceFileLoader("cios_agent", "/root/cios/bin/cios-agent"))
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)

# Point the agent's triage at a FRESH isolated state (unit section already
# recorded an uptime decision in `tmp`; integration must not dedupe-hit it).
tmp = Path(tempfile.mkdtemp(prefix="triage-test-int-"))
agent.triage.STATE_DIR = tmp
agent.triage.STATE_FILE = tmp / "triage-state.json"
agent.triage.LOG_FILE = tmp / "triage-log.jsonl"
agent.triage.APPROVERS_FILE = tmp / "approvers.json"
agent.triage.CONFIG_FILE = tmp / "triage-config.json"
agent.drive_log = lambda *a, **k: None
agent.board_log = lambda *a, **k: Path("/tmp/boardlog-test")

pending_before = set((agent.load_pending().get("items") or {}).keys())


class FakeTG:
    token = "fake"

    def __init__(self):
        self.sends = []

    def send_chat_action(self, chat_id, action="typing"):
        return True

    def send_message(self, chat_id, text, reply_markup=None):
        self.sends.append({"chat_id": chat_id, "text": text, "markup": reply_markup})
        return {"message_id": 9000 + len(self.sends)}


def dm(text):
    return {"message": {"text": text, "chat": {"id": agent.ADAM_ID, "type": "private"},
                        "from": {"id": agent.ADAM_ID}}}


# (a) routine: uptime executes, NO approval message (no markup, no pending)
tg = FakeTG()
agent.handle_message(tg, dm("uptime"), "message", None)
markup_sends = [s for s in tg.sends if s["markup"]]
check("(a) routine: no approval message to Adam", len(markup_sends) == 0, str(tg.sends)[:300])
check("(a) routine: result replied", any("routine triage" in s["text"] for s in tg.sends))
pending_after_a = set((agent.load_pending().get("items") or {}).keys())
check("(a) routine: no pending approval stored", pending_after_a == pending_before)
st = json.loads((tmp / "triage-state.json").read_text())
check("(a) routine: triage recorded executed",
      any(v.get("status") == "executed-routine" for v in st["requests"].values()))

# (b-fake) critical: install waits for Adam, approval message WITH buttons, not executed
tg2 = FakeTG()
agent.handle_message(tg2, dm("install htop"), "message", None)
markup2 = [s for s in tg2.sends if s["markup"]]
check("(b) critical: approval message sent", len(markup2) == 1)
check("(b) critical: labeled critical with category",
      bool(markup2) and "Critical decision" in markup2[0]["text"] and "Category:" in markup2[0]["text"])
pending_after_b = set((agent.load_pending().get("items") or {}).keys())
check("(b) critical: pending stored, awaiting tap", len(pending_after_b - pending_after_a) == 1)
st = json.loads((tmp / "triage-state.json").read_text())
check("(b) critical: triage pending-critical, not executed",
      any(v.get("status") == "pending-critical" for v in st["requests"].values())
      and not any(v.get("command", "").startswith("apt-get update &&") and v.get("status") == "executed-routine"
                  for v in st["requests"].values()))

# (c) fallback through handle_message: approvers unavailable -> routine goes to Adam
agent.triage.set_approver("muse", False, "test-c")
agent.triage.set_approver("grok", False, "test-c")
tg3 = FakeTG()
agent.handle_message(tg3, dm("apt update"), "message", None)
markup3 = [s for s in tg3.sends if s["markup"]]
check("(c) fallback: routine routed to Adam with buttons", len(markup3) == 1)
check("(c) fallback: labeled fallback approver",
      bool(markup3) and "fallback approver" in markup3[0]["text"])
agent.triage.set_approver("muse", True, "restored")
agent.triage.set_approver("grok", True, "restored")

# ---------- live (b): real Telegram critical TEST to Adam ----------
if os.environ.get("TRIAGE_LIVE_TEST") == "1":
    env = agent.load_env()
    token = env.get("TELEGRAM_BOT_TOKEN") or ""
    check("(live) token present", bool(token))
    real = agent.Telegram(token)
    # Use the REAL triage state for the live record.
    agent.triage.STATE_DIR = Path("/root/cios/state/tg-approvals")
    agent.triage.STATE_FILE = agent.triage.STATE_DIR / "triage-state.json"
    agent.triage.LOG_FILE = agent.triage.STATE_DIR / "triage-log.jsonl"
    agent.triage.APPROVERS_FILE = agent.triage.STATE_DIR / "approvers.json"
    agent.triage.CONFIG_FILE = agent.triage.STATE_DIR / "triage-config.json"
    plan = agent._need_approve(
        "admin", "echo triage-test-critical-ok",
        "[TEST] Approval triage critical-path test — harmless echo. "
        "Approve runs the echo; Reject cancels. Either is fine.")
    tr = agent.triage.route(plan["kind"], plan["command"], plan["summary"], "triage live test")
    check("(live) classified critical", tr["verdict"] == "critical", str(tr))
    markup = {"inline_keyboard": [[
        {"text": "Approve", "callback_data": "ok:" + plan["token"]},
        {"text": "Reject", "callback_data": "no:" + plan["token"]},
    ]]}
    body = agent.triage.critical_text(plan["summary"], plan["command"], tr,
                                      fallback=bool(tr.get("fallback")))
    # Adam uses the bot in the CIOS channel (DM chat does not exist).
    sent = real.send_message(agent.CHANNEL_ID, body, reply_markup=markup)
    mid = (sent or {}).get("message_id")
    check("(live) critical TEST reached Adam on Telegram", bool(mid), str(sent)[:200])
    agent.store_approval(plan["token"], plan["kind"], plan["command"], agent.CHANNEL_ID, mid)
    agent.triage.record(tr["fingerprint"], verdict="critical", category=tr["category"],
                        status="pending-critical", token=plan["token"], created=time.time(),
                        kind=plan["kind"], command=plan["command"], summary=plan["summary"])
    pend = agent.load_pending().get("items") or {}
    check("(live) pending stored for real tap", plan["token"] in pend)
    check("(live) not auto-approved", pend.get(plan["token"], {}).get("used") is not True)
    print(f"LIVE-TEST message_id={mid} token_fp={tr['fingerprint']}")

print("RESULT:", "ALL PASS" if not FAIL else f"{len(FAIL)} FAILURES: {FAIL}")
sys.exit(1 if FAIL else 0)
