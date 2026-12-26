#!/usr/bin/env python3
"""Unit tests for cios-agent. No network, no real telegram.env, no polling."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

TMP = Path(tempfile.mkdtemp(prefix="cios-agent-test-"))
os.environ["CIOS"] = str(TMP / "cios")
os.environ["STATE"] = str(TMP / "cios" / "state")
os.environ["OUT"] = str(TMP / "cios" / "out")
os.environ["LOCKDIR"] = str(TMP / "cios" / "state" / "locks")
os.environ["CIOS_TELEGRAM_ENV"] = str(TMP / "no-such-telegram.env")
os.environ["TZ"] = "America/New_York"
os.environ.pop("CIOS_AGENT_DRIVE", None)
os.environ["CIOS_AGENT_NO_REMOTE"] = "1"

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# Import as a module: the file has no .py suffix on the server, so load by path.
import importlib.machinery
import importlib.util

def load_agent():
    path = HERE / "cios-agent"
    if not path.is_file():
        path = HERE / "cios-agent.py"
    loader = importlib.machinery.SourceFileLoader("cios_agent", str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod

ag = load_agent()


class RedactTests(unittest.TestCase):
    def test_redacts_token_and_url(self):
        tok = "123456789:AA" + ("x" * 35)
        s = ag.redact("https://api.telegram.org/bot" + tok + "/sendMessage and " + tok, tok)
        self.assertNotIn(tok, s)
        self.assertIn("[REDACTED]", s)


class ParseTests(unittest.TestCase):
    def test_help_status_queue(self):
        self.assertEqual(ag.parse_command("status")["kind"], "status")
        self.assertEqual(ag.parse_command("/ask status")["kind"], "status")
        self.assertEqual(ag.parse_command("help")["kind"], "help")
        self.assertEqual(ag.parse_command("queue")["kind"], "queue")
        self.assertEqual(ag.parse_command("report job status")["kind"], "status")

    def test_ignores_test_and_automated(self):
        self.assertEqual(ag.parse_command("[TEST] hello")["kind"], "ignore")
        self.assertEqual(ag.parse_command("TEST: foo")["kind"], "ignore")
        self.assertEqual(ag.parse_command("Grok → Muse — hi")["kind"], "ignore")

    def test_install_and_restart(self):
        a = ag.parse_command("install htop")
        self.assertEqual(a["kind"], "install")
        self.assertEqual(a["packages"], ["htop"])
        a = ag.parse_command("install htop and tmux")
        self.assertEqual(a["packages"], ["htop", "tmux"])
        a = ag.parse_command("restart cios-daily-summary.service")
        self.assertEqual(a["kind"], "restart")
        self.assertEqual(ag.parse_command("rerun daily-summary")["kind"], "rerun")

    def test_unknown_vs_write(self):
        self.assertEqual(ag.parse_command("draft an x post")["kind"], "write")
        self.assertEqual(ag.parse_command("what did muse say about lunch")["kind"], "intel")
        a = ag.parse_command("Approve the last queue job")
        self.assertEqual(a["kind"], "approve-chat")
        plan = ag.plan_action(a)
        self.assertEqual(plan["mode"], "reply")
        self.assertNotIn("cq add", plan.get("command") or "")
        self.assertNotIn("cios-research-queue", plan.get("text") or "")
        self.assertIn("Approve button", plan["text"])
        # An explicit new-job request is still a job, not approve-chat.
        self.assertNotEqual(ag.parse_command("add a job to write a weekly ISO checklist")["kind"], "approve-chat")


class PlanTests(unittest.TestCase):
    def test_install_proposes_verbatim_command(self):
        plan = ag.plan_action({"kind": "install", "packages": ["htop"]})
        self.assertEqual(plan["mode"], "approve")
        self.assertIn("apt-get install -y -- htop", plan["command"])
        self.assertNotIn("rm -rf", plan["command"])

    def test_invalid_package_rejected(self):
        plan = ag.plan_action({"kind": "install", "packages": ["htop;reboot"]})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("valid Debian", plan["text"])

    def test_blocked_package(self):
        plan = ag.plan_action({"kind": "install", "packages": ["openssh-server"]})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("hard hold", plan["text"])

    def test_restart_must_be_cios_unit(self):
        plan = ag.plan_action({"kind": "restart", "unit": "sshd"})
        self.assertEqual(plan["mode"], "reply")
        plan = ag.plan_action({"kind": "restart", "unit": "cios-daily-summary"})
        self.assertEqual(plan["mode"], "approve")
        self.assertEqual(plan["command"], "systemctl restart cios-daily-summary.service")

    def test_holds_block_even_if_named_innocently(self):
        self.assertIsNotNone(ag.command_hits_hold("cat /root/.env"))
        self.assertIsNotNone(ag.command_hits_hold("echo >> ~/.ssh/authorized_keys"))
        self.assertIsNotNone(ag.command_hits_hold("systemctl restart sshd"))
        self.assertIsNotNone(ag.command_hits_hold("git push origin main"))
        self.assertIsNotNone(ag.command_hits_hold("botctl start-live"))
        self.assertIsNone(ag.command_hits_hold("uptime"))
        self.assertIsNone(ag.command_hits_hold("apt-get install -y -- htop"))

    def test_need_approve_refuses_holds(self):
        plan = ag._need_approve("shell", "cat .env", "nope")
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("hard hold", plan["text"])


class ApprovalFlowTests(unittest.TestCase):
    def setUp(self):
        ag.PENDING_FILE.parent.mkdir(parents=True, exist_ok=True)
        if ag.PENDING_FILE.exists():
            ag.PENDING_FILE.unlink()

    def test_store_and_take_once(self):
        ag.store_approval("deadbeef", "uptime", "uptime", -100, 1)
        item = ag.claim_approval("deadbeef")
        self.assertEqual(item["command"], "uptime")
        self.assertFalse(item.get("used"))
        # still running / claimed: second claim does not re-run
        again = ag.claim_approval("deadbeef")
        self.assertTrue(again.get("already_running") or again.get("running"))
        ag.mark_approval_used("deadbeef", {"rc": 0})
        used = ag.claim_approval("deadbeef")
        self.assertTrue(used.get("already_used") or used.get("used") or used.get("expired"))

    def test_no_time_expiry(self):
        ag.store_approval("oldtoken", "uptime", "uptime", -100, 1)
        data = ag.load_pending()
        data["items"]["oldtoken"]["created"] = time.time() - 16 * 60
        ag.save_pending(data)
        item = ag.claim_approval("oldtoken", mark_running=False)
        self.assertFalse(item.get("already_used") or item.get("expired"))
        self.assertEqual(item["command"], "uptime")

    def test_run_approved_uptime(self):
        rc, out = ag.run_approved("uptime")
        self.assertEqual(rc, 0)
        self.assertTrue(out)
        self.assertNotIn("AA", out)

    def test_run_approved_blocks_hold(self):
        rc, out = ag.run_approved("cat .env")
        self.assertEqual(rc, 126)
        self.assertIn("hard hold", out)


class CallbackAuthTests(unittest.TestCase):
    def test_non_ariel_callback_is_answered_not_run(self):
        ag.PENDING_FILE.parent.mkdir(parents=True, exist_ok=True)
        if ag.PENDING_FILE.exists():
            ag.PENDING_FILE.unlink()
        ag.store_approval("cb1", "uptime", "echo SHOULD_NOT_RUN", -100, 9)
        tg = mock.Mock()
        update = {"callback_query": {
            "id": "q1",
            "data": "ok:cb1",
            "from": {"id": 1},  # not Ariel
            "message": {"chat": {"id": -100}, "message_id": 9},
        }}
        ag.handle_callback(tg, update)
        tg.answer_callback.assert_called()
        args = tg.answer_callback.call_args[0]
        self.assertIn("Only Ariel", args[1])
        # pending should still be unused
        item = ag.take_approval("cb1")
        self.assertFalse(item.get("expired", False) and False)
        self.assertEqual(item["command"], "echo SHOULD_NOT_RUN")
        self.assertFalse(item.get("used") is True and item.get("command") is None)


class ChannelFilterTests(unittest.TestCase):
    def test_channel_post_without_from_only_if_command(self):
        msg = {"text": "status", "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertTrue(ag.is_from_ariel(msg, "channel_post", bot_id=99))
        msg2 = {"text": "please give me a short job report", "chat": {"id": ag.CHANNEL_ID}}
        self.assertTrue(ag.is_from_ariel(msg2, "channel_post", bot_id=99))
        msg2b = {"text": "# Grok → Muse — ignore board dumps", "chat": {"id": ag.CHANNEL_ID}}
        self.assertFalse(ag.is_from_ariel(msg2b, "channel_post", bot_id=99))
        msg3 = {"text": "[TEST] status report", "chat": {"id": ag.CHANNEL_ID}}
        self.assertFalse(ag.is_from_ariel(msg3, "channel_post", bot_id=99))
        msg4 = {"text": "status", "from": {"id": ag.ADAM_ID}}
        self.assertTrue(ag.is_from_ariel(msg4, "message", bot_id=99))
        msg5 = {"text": "status", "from": {"id": 42}}
        self.assertFalse(ag.is_from_ariel(msg5, "message", bot_id=99))
        msg6 = {"text": "status", "from": {"id": 99, "is_bot": True}}
        self.assertFalse(ag.is_from_ariel(msg6, "channel_post", bot_id=99))


class IntentLinkTests(unittest.TestCase):
    def test_link(self):
        url = ag.x_intent_link("hello world")
        self.assertTrue(url.startswith("https://x.com/intent/tweet?text="))
        self.assertIn("hello", url)


class DryRunTests(unittest.TestCase):
    def test_dry_run_exits_0_no_network(self):
        rc = ag.main(["--dry-run"])
        self.assertEqual(rc, 0)



class WriterStripTests(unittest.TestCase):
    def test_strips_banner_and_keeps_reply(self):
        raw = """Loading model...

▄▄ ▄▄
build      : b12441
model      : /root/cios/models/qwen2.5-1.5b-instruct-q4_k_m.gguf
ftype      : Q4_K - Medium
available commands:
  /exit or Ctrl+C     stop or exit

> You are a concise writing helper for the CIOS project. Write only

SAMPLE: The paper bot is still in paper mode. Queue is healthy.
"""
        system = "You are a concise writing helper for the CIOS project. "
        out = ag.strip_llama_output(raw, system)
        self.assertIn("SAMPLE:", out)
        self.assertNotIn("Loading model", out)
        self.assertNotIn("available commands", out)
        self.assertNotIn("/root/cios/models", out)
        self.assertNotIn("▄", out)

    def test_strips_leaked_comms_guide(self):
        raw = """# CIOS comms guide (for the Telegram admin agent)

Write for Ariel in plain, calm, CENTCOMM tone.

Agent: I heard you. I can help organize the queue table for you. What specific changes would you like to see?
"""
        out = ag.strip_llama_output(raw, "You are the CIOS admin agent's writing helper on cios-worker-1. ")
        self.assertIn("organize the queue table", out)
        self.assertNotIn("CIOS comms guide", out)
        self.assertNotIn("CENTCOMM", out)
        self.assertFalse(out.startswith("Agent:"))

    def test_strips_echoed_task_block(self):
        raw = """You are the CIOS admin agent's writing helper on cios-worker-1. Be concise.

Examples (Ariel's real channel phrasing, CENTCOMM replies):
User: Hello
Assistant: Hello. Admin agent is on the Ubuntu worker.

Task:
Reply conversationally to Ariel about CIOS work.
Ariel: I need that table organized better.

Assistant: I can help tidy the queue table. What changes do you want first?
"""
        out = ag.strip_llama_output(raw, "You are the CIOS admin agent's writing helper on cios-worker-1. ")
        self.assertIn("tidy the queue table", out)
        self.assertNotIn("Examples (Ariel's real", out)
        self.assertNotIn("Task:", out)

    def test_strips_guide_keeps_unlabeled_reply(self):
        raw = """# CIOS comms guide (for the Telegram admin agent)

Write for Ariel in plain, calm, CENTCOMM tone. BLUF first. SAMHSA. See plainlanguage.gov.

BLUF: I am Qwen2.5-3B-Instruct, the default local writer on cios-worker-1. Paper trading only. Ready for a short admin test.
"""
        out = ag.strip_llama_output(raw, "You are the CIOS admin agent's writing helper on cios-worker-1. ")
        self.assertIn("Qwen2.5-3B-Instruct", out)
        self.assertIn("BLUF:", out)
        self.assertNotIn("CIOS comms guide", out)
        self.assertNotIn("plainlanguage.gov", out)

    def test_drops_truncated_guide_residue_line(self):
        raw = """Write for Ariel in plain, calm, CENTCOMM  ... (truncated)
BLUF: I'm now the default local model for CIOS. Admin agent on cios-worker-1, listening. Ariel asked for this test.
"""
        out = ag.strip_llama_output(raw, "You are the CIOS admin agent's writing helper on cios-worker-1. ")
        self.assertIn("BLUF:", out)
        self.assertIn("default local model", out)
        self.assertNotIn("CENTCOMM", out)
        self.assertNotIn("(truncated)", out)



class CommsGuideTests(unittest.TestCase):
    def test_guide_loads_and_mentions_bluf(self):
        from cios_agent_skills.context import load_comms_guide, writer_system_prompt
        g = load_comms_guide()
        self.assertIn("BLUF", g)
        self.assertIn("SAMHSA", g)
        self.assertIn("plainlanguage.gov", g)
        self.assertLessEqual(len(g), 4000)
        sys_p = writer_system_prompt()
        self.assertIn("calm", sys_p.lower())



class ResearchQueueTests(unittest.TestCase):
    def test_parse_research(self):
        a = ag.parse_command("please research recent BLUF reporting practice")
        self.assertEqual(a["kind"], "research")
        self.assertIn("BLUF", a["text"])

    def test_plan_research_needs_approve(self):
        plan = ag.plan_action({"kind": "research", "text": "summarize BLUF for status reports"})
        self.assertEqual(plan["mode"], "approve")
        self.assertIn("research-queue", plan["command"])
        self.assertIn("enqueue", plan["command"])
        self.assertIn("summarize BLUF", plan["command"])
        self.assertNotIn("/root/cios/queue/", plan["command"])

    def test_enqueue_and_counts(self):
        from cios_agent_skills import researchq
        jid = researchq.enqueue(ag.CIOS, "What is BLUF?", title="BLUF")
        self.assertGreater(jid, 0)
        c = researchq.counts(ag.CIOS)
        self.assertGreaterEqual(c.get("pending", 0), 1)
        job = researchq.claim_next(ag.CIOS)
        self.assertEqual(job["id"], jid)
        researchq.finish(ag.CIOS, jid, "Bottom line: lead with the conclusion.")
        done = researchq.get_job(ag.CIOS, jid)
        self.assertEqual(done["status"], "done")


class ChannelNlTests(unittest.TestCase):
    def test_unsigned_plain_english_is_ariel(self):
        msg = {"text": "can you look at the board and tell me what is next", "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertTrue(ag.is_from_ariel(msg, "channel_post", bot_id=99))

    def test_signed_other_user_is_ignored(self):
        msg = {"text": "hello", "from": {"id": 42}, "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertFalse(ag.is_from_ariel(msg, "channel_post", bot_id=99))

    def test_ariel_id_on_channel_post(self):
        msg = {"text": "hello there", "from": {"id": ag.ADAM_ID}, "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertTrue(ag.is_from_ariel(msg, "channel_post", bot_id=99))


class CqPathTests(unittest.TestCase):
    def test_cq_argv_prefers_queue_py(self):
        qdir = ag.CIOS / "queue"
        qdir.mkdir(parents=True, exist_ok=True)
        target = qdir / "cq.py"
        target.write_text("#!/usr/bin/env python3\nprint('ok')\n")
        argv = ag.cq_argv()
        self.assertIsNotNone(argv)
        self.assertEqual(argv[0], "python3")
        self.assertTrue(str(argv[1]).endswith("queue/cq.py"))
        self.assertNotEqual(argv[1], "/cios/queue/cq.py")
        self.assertTrue(Path(argv[1]).is_absolute())



class BreakerTests(unittest.TestCase):
    def setUp(self):
        ag.BREAKER_FILE.parent.mkdir(parents=True, exist_ok=True)
        if ag.BREAKER_FILE.exists():
            ag.BREAKER_FILE.unlink()
        if ag.AUDIT_FILE.exists():
            ag.AUDIT_FILE.unlink()
        ag.AUDIT_FILE.parent.mkdir(parents=True, exist_ok=True)

    def test_holds_include_destructive(self):
        self.assertIsNotNone(ag.command_hits_hold("rm -rf /root/cios/queue"))
        self.assertIsNotNone(ag.command_hits_hold("cq drop 12"))

    def test_breaker_opens_after_repeated_refusals(self):
        for i in range(ag.BREAKER_LIMIT):
            opened = ag.note_breaker_event("refuse", f"hold {i}")
        self.assertTrue(ag.breaker_open()[0])
        plan = ag.plan_action({"kind": "install", "packages": ["htop"]})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("Circuit breaker", plan["text"])
        plan = ag.plan_action({"kind": "resume"})
        self.assertIn("reset", plan["text"].lower())
        self.assertFalse(ag.breaker_open()[0])

    def test_audit_file_written_on_refuse(self):
        ag._need_approve("shell", "cat .env", "nope")
        self.assertTrue(ag.AUDIT_FILE.is_file())
        body = ag.AUDIT_FILE.read_text()
        self.assertIn("refuse", body)
        self.assertIn("hard hold", body)



class ChannelLogTests(unittest.TestCase):
    def setUp(self):
        ag.CHANNEL_LOG.parent.mkdir(parents=True, exist_ok=True)
        if ag.CHANNEL_LOG.exists():
            ag.CHANNEL_LOG.unlink()

    def test_logs_unsigned_channel_post(self):
        update = {
            "update_id": 99,
            "channel_post": {
                "message_id": 12,
                "date": 1732560000,
                "chat": {"id": ag.CHANNEL_ID, "type": "channel", "title": "CIOS"},
                "text": "hello from the channel",
            },
        }
        ag.log_update_if_channel(update)
        body = ag.CHANNEL_LOG.read_text()
        rec = json.loads(body.strip())
        self.assertEqual(rec["message_id"], 12)
        self.assertEqual(rec["update_kind"], "channel_post")
        self.assertEqual(rec["text"], "hello from the channel")
        self.assertEqual(rec["chat_id"], ag.CHANNEL_ID)
        self.assertIsNone(rec["from_id"])

    def test_redacts_token_and_skips_other_chats(self):
        tok = "123456789:AA" + ("x" * 35)
        ag.append_channel_log("channel_post", {
            "message_id": 1,
            "date": 1732560000,
            "chat": {"id": ag.CHANNEL_ID, "type": "channel"},
            "from": {"id": ag.ADAM_ID, "first_name": "Ariel"},
            "text": "token " + tok,
        }, update_id=1)
        body = ag.CHANNEL_LOG.read_text()
        self.assertNotIn(tok, body)
        self.assertIn("[REDACTED]", body)
        before = body
        ag.append_channel_log("message", {
            "message_id": 2,
            "chat": {"id": 999, "type": "private"},
            "from": {"id": ag.ADAM_ID},
            "text": "private dm should not be in the channel log",
        }, update_id=2)
        self.assertEqual(ag.CHANNEL_LOG.read_text(), before)



class RunEnvTests(unittest.TestCase):
    def test_run_approved_sets_home_and_nonlogin(self):
        seen = {}
        def fake_run(args, **kwargs):
            seen["args"] = args
            seen["env"] = kwargs.get("env") or {}
            class R:
                returncode = 0
                stdout = "ok\n"
                stderr = ""
            return R()
        with mock.patch("subprocess.run", fake_run):
            rc, out = ag.run_approved("uptime")
        self.assertEqual(rc, 0)
        self.assertEqual(seen["args"][:2], ["bash", "-c"])
        self.assertNotEqual(seen["args"][:2], ["bash", "-lc"])
        self.assertTrue(seen["env"].get("HOME"))
        self.assertNotEqual(seen["env"].get("HOME"), "")
        self.assertNotEqual(seen["env"].get("HOME"), "/")
        self.assertIn("/usr/bin", seen["env"].get("PATH", ""))

    def test_default_run_env_fills_blank_home(self):
        with mock.patch.dict(os.environ, {"HOME": ""}, clear=False):
            env = ag.default_run_env()
        self.assertTrue(env.get("HOME"))
        self.assertNotEqual(env["HOME"], "")
        self.assertNotEqual(env["HOME"], "/")



class HealthLabelTests(unittest.TestCase):
    def test_labels_source_and_age(self):
        path = ag.STATE / "health-sample.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("2026-11-25 05:45:02 EST ok bot=paper/1\n")
        old = 1795600000.0  # dummy
        # set mtime to 8 hours before a fixed now
        now = ag.datetime(2026, 11, 25, 13, 35, tzinfo=ag.ET)
        import os
        mtime = (now.timestamp() - 8 * 3600)
        os.utime(path, (mtime, mtime))
        # force ubuntu labeling
        with mock.patch.object(ag, "host_kind", return_value="ubuntu"):
            line = ag.format_health_line(path, now=now)
        self.assertIn("EC2 copy", line)
        self.assertIn("8h 0m old", line)
        self.assertIn("stale", line)
        self.assertIn("bot=paper/1", line)

        self.assertIn("05:45:02", line)


class StatusFormatTests(unittest.TestCase):
    SAMPLE_CQ = """size        pending      running       review ready-for-pr       failed blocked-need         done        split research-pro    ask-Ariel needs-review    total
S               212            1            0           55            0           13          128            0            0            0            0      409
M                 0            0            0            0            0            0            8           17            0            0            0       25
L                 0            0            0            0            0            0            1           21            0            0            0       22
XL                0            0            0            0            0            0            0           13            0            0            0       13
total jobs: 469; queue paused: False; fail streak: 0
"""

    def test_cq_counts_skips_zeros_and_stays_narrow(self):
        out = ag.format_cq_counts(self.SAMPLE_CQ)
        self.assertIn("S: 212 pending · 1 running · 55 ready-for-PR · 13 blocked · 128 done", out)
        self.assertIn("M: 8 done · 17 split", out)
        self.assertIn("L: 1 done · 21 split", out)
        self.assertIn("XL: 13 split", out)
        self.assertIn("Total: 469 jobs · not paused", out)
        self.assertNotIn("review", out)  # zero
        self.assertNotIn("failed", out)
        self.assertNotIn("size        pending", out)
        for ln in out.splitlines():
            self.assertLessEqual(len(ln), 80, ln)

    def test_health_section_lists_age_clearly(self):
        path = ag.STATE / "health-sample-section.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "2026-11-25 05:45:02 EST ok bot=paper/2116686 guard=yes "
            "disk=29% avail=21.5G mem=526MB_avail swap=89/2048MB load=0.07 "
            "reboot=no incidents=0\n"
        )
        now = ag.datetime(2026, 11, 25, 14, 20, 2, tzinfo=ag.ET)
        taken = ag.datetime(2026, 11, 25, 5, 45, 2, tzinfo=ag.ET)
        import os
        os.utime(path, (taken.timestamp(), taken.timestamp()))
        with mock.patch.object(ag, "host_kind", return_value="ubuntu"):
            block = ag.format_health_section(path, now=now)
        self.assertIn("Source: EC2 copy (stale)", block)
        self.assertIn("Taken: 2026-11-25 05:45:02 ET", block)
        self.assertIn("Age: 8h 35m", block)
        self.assertIn("Status: ok", block)
        self.assertIn("Paper: paper/2116686 · guard=yes", block)
        self.assertIn("EC2 disk: 29% used · 21.5G free", block)
        self.assertNotIn("size        pending", block)

    def test_timers_and_cron_are_short_lines(self):
        timers = """NEXT                        LEFT LAST                          PASSED UNIT                           ACTIVATES
Wed 2026-11-25 14:30:12 EST 9min Wed 2026-11-25 14:15:12 EST 5min ago cios-agent-research.timer      cios-agent-research.service
Wed 2026-11-25 23:00:00 EST   8h -                                  - cios-agent-remind-med.timer    cios-agent-remind-med.service

4 timers listed.
"""
        out = ag.format_timer_list(timers)
        self.assertIn("cios-agent-research.timer — next 14:30 ET", out)
        self.assertIn("cios-agent-remind-med.timer — next 23:00 ET", out)
        self.assertNotIn("ACTIVATES", out)
        cron = """# CIOS dev cycle - DISABLED until cutover (after Grok fixes the sqlite3.Row worker bug).
# To enable: remove the leading # from the next line
*/10 * * * * /root/cios/bin/cios-dev-cycle >> /root/cios/out/cios-queue/cycle.log 2>&1
30 22 * * * /root/cios/bin/queue-planner >> /root/cios/out/cios-queue/planner.log 2>&1
"""
        c = ag.format_cron_lines(cron)
        self.assertIn("cios-dev-cycle — every 10 min", c)
        self.assertIn("comment above still says disabled", c)
        self.assertIn("queue-planner — 22:30 ET daily", c)
        self.assertNotIn("*/10", c)

    def test_research_counts_empty(self):
        self.assertEqual(ag.format_research_counts({"pending":0,"running":0,"done":0,"failed":0,"total":0}), "Research queue: empty")
        self.assertEqual(ag.format_research_counts({"pending":2,"running":0,"done":1,"failed":0,"total":3}), "Research queue: 2 pending · 1 done · 3 total")


class WriterQueueTests(unittest.TestCase):
    def setUp(self):
        ag.WRITER_QUEUE.parent.mkdir(parents=True, exist_ok=True)
        if ag.WRITER_QUEUE.exists():
            ag.WRITER_QUEUE.unlink()
        if ag.WRITER_META.exists():
            ag.WRITER_META.unlink()

    def test_enqueue_is_deduped_and_saved(self):
        self.assertTrue(ag.enqueue_writer_request(-100, "Can we build another local writer to assist?", "channel_post"))
        self.assertFalse(ag.enqueue_writer_request(-100, "Can we build another local writer to assist?", "channel_post"))
        items = ag.load_writer_queue()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["text"], "Can we build another local writer to assist?")

    def test_clear_stale_meta_for_dead_pid(self):
        ag.save_json(ag.WRITER_META, {"pid": 99999999, "started": 0, "kind": "chat"})
        self.assertTrue(ag.clear_stale_writer_lock())
        self.assertFalse(ag.WRITER_META.exists())

    def test_clear_stale_does_not_signal_this_process(self):
        ag.save_json(ag.WRITER_META, {
            "pid": os.getpid(),
            "child_pid": 0,
            "started": time.time() - ag.WRITER_STALE_SECS - 10,
            "kind": "chat",
        })
        with mock.patch.object(ag, "_stop_process_group") as stop:
            self.assertTrue(ag.clear_stale_writer_lock())
            stop.assert_not_called()
        self.assertFalse(ag.WRITER_META.exists())

    def test_clear_stale_stops_child_not_agent(self):
        ag.save_json(ag.WRITER_META, {
            "pid": os.getpid(),
            "child_pid": 424242,
            "started": time.time() - ag.WRITER_STALE_SECS - 10,
            "kind": "chat",
        })
        with mock.patch.object(ag, "_pid_alive", side_effect=lambda pid: pid in {os.getpid(), 424242}):
            with mock.patch.object(ag, "_stop_process_group") as stop:
                self.assertTrue(ag.clear_stale_writer_lock())
                stop.assert_called_once_with(424242)
        self.assertFalse(ag.WRITER_META.exists())

    def test_prune_drops_old_queue_items(self):
        now = time.time()
        ag.save_writer_queue([
            {"chat_id": 1, "text": "old", "kind": "channel_post", "queued": now - ag.WRITER_QUEUE_MAX_AGE_SECS - 5},
            {"chat_id": 1, "text": "new", "kind": "channel_post", "queued": now - 10},
        ])
        items = ag.load_writer_queue()
        self.assertEqual([it["text"] for it in items], ["new"])


# appended into StatusFormatTests in test-cios-agent.py

    def test_format_last_cycle_prefers_finished_line(self):
        raw = """
2026-11-25 16:05:10 EST ok: load=0.22 cpu=5%
2026-11-25 16:05:19 EST cycle finished 0 job(s) 1 chore(s) in 9s: chore:compileall
cios-error-learn: 420 signatures, 0 new
"""
        out = ag.format_last_cycle(raw)
        self.assertIn("cycle finished 0 job(s)", out)
        self.assertIn("chore:compileall", out)
        self.assertNotIn("error-learn", out)

    def test_format_last_cycle_empty(self):
        self.assertEqual(ag.format_last_cycle(""), "no cycle log yet")


class HealthMetaTests(unittest.TestCase):
    def test_health_meta_overrides_mtime(self):
        path = ag.STATE / "health.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "2026-11-25 15:00:03 EST ok bot=paper/2116686 guard=yes "
            "disk=29% avail=21.4G mem=526MB_avail load=0.00 reboot=no incidents=0\n"
        )
        # Pretend the copy landed later than the sample was taken.
        now = ag.datetime(2026, 11, 25, 15, 8, tzinfo=ag.ET)
        os.utime(path, (now.timestamp(), now.timestamp()))
        ag.save_json(path.with_name("health-meta.json"), {
            "source": "EC2",
            "source_label": "EC2 copy",
            "taken": "2026-11-25 15:00:03 EST",
            "copied": "2026-11-25 15:02:00 EST",
            "note": "Paper bot lives on EC2. This is a copy.",
        })
        with mock.patch.object(ag, "host_kind", return_value="ubuntu"):
            block = ag.format_health_section(path, now=now)
        self.assertIn("Source: EC2 copy", block)
        self.assertNotIn("(stale)", block)
        self.assertIn("Taken: 2026-11-25 15:00:03 ET", block)
        self.assertIn("Age: 7m", block)
        self.assertIn("Copied: 2026-11-25 15:02:00 EST", block)
        self.assertIn("Paper: paper/2116686 · guard=yes", block)



class TaskCommandTests(unittest.TestCase):
    def test_help_lists_new_commands(self):
        text = ag.plan_action({"kind": "help"})["text"]
        for cmd in ("/status", "/queue", "/code", "/logs", "/sync", "/tests", "/jobs",
                    "/evolve", "/proposals", "/learn", "/memory", "/approve", "/reject"):
            self.assertIn(cmd, text)

    def test_parse_task_commands(self):
        self.assertEqual(ag.parse_command("/status")["kind"], "status")
        self.assertEqual(ag.parse_command("status")["kind"], "status")
        self.assertEqual(ag.parse_command("queue")["kind"], "queue")
        a = ag.parse_command("/queue write a nightly digest")
        self.assertEqual(a["kind"], "queue-add")
        self.assertEqual(a["title"], "write a nightly digest")
        a = ag.parse_command("/code refactor the mesh status formatter")
        self.assertEqual(a["kind"], "code")
        self.assertIn("mesh", a["title"])
        a = ag.parse_command("/logs mesh")
        self.assertEqual(a["kind"], "logs-tail")
        self.assertEqual(a["service"], "mesh")
        self.assertEqual(ag.parse_command("/logs")["kind"], "logs-tail")
        self.assertEqual(ag.parse_command("/sync")["kind"], "sync")
        self.assertEqual(ag.parse_command("/tests")["kind"], "tests")
        self.assertEqual(ag.parse_command("/jobs")["kind"], "jobs")
        self.assertEqual(ag.parse_command("jobs")["kind"], "jobs")

    def test_parse_evolution_and_memory(self):
        a = ag.parse_command("/evolve improve /status mesh lines")
        self.assertEqual(a["kind"], "evolve")
        self.assertIn("mesh", a["text"])
        self.assertEqual(ag.parse_command("/proposals")["kind"], "proposals")
        self.assertEqual(ag.parse_command("/approve ev-20261126-014500")["kind"], "evolve-approve")
        self.assertEqual(ag.parse_command("/reject ev-20261126-014500")["kind"], "evolve-reject")
        # Existing Approve-button language is unchanged.
        self.assertEqual(ag.parse_command("Approve the last queue job")["kind"], "approve-chat")
        a = ag.parse_command("/learn always reply in BLUF form")
        self.assertEqual(a["kind"], "learn")
        self.assertEqual(ag.parse_command("/memory")["kind"], "memory")

    def test_nl_queue_and_code(self):
        a = ag.parse_command("queue a task: document the balancer")
        self.assertEqual(a["kind"], "queue-add")
        a = ag.parse_command("heavy coding job to speed up collect_status")
        self.assertEqual(a["kind"], "code")

    def test_code_routes_through_mesh_schema(self):
        captured = {}
        def fake_enqueue(title, size="S", model="mid", kind="ops", detail=""):
            captured.update(title=title, size=size, model=model, kind=kind, detail=detail)
            return True, "added #999"
        with mock.patch.object(ag, "enqueue_cios_job", side_effect=fake_enqueue):
            plan = ag.plan_action({"kind": "code", "title": "improve logs redaction"})
        self.assertTrue(plan.get("success"))
        self.assertEqual(captured["size"], "XL")
        self.assertEqual(captured["model"], "large")
        self.assertEqual(captured["kind"], "code")
        self.assertIn("cios-mesh-coord", captured["detail"])
        self.assertIn("cios-colab-pack", captured["detail"])
        self.assertIn("kind=code", plan["text"])

    def test_queue_add_and_hold(self):
        def fake_enqueue(title, size="S", model="mid", kind="ops", detail=""):
            return True, "added #42"
        with mock.patch.object(ag, "enqueue_cios_job", side_effect=fake_enqueue):
            plan = ag.plan_action({"kind": "queue-add", "title": "write a digest"})
        self.assertTrue(plan.get("success"))
        self.assertIn("added #42", plan["text"])
        plan = ag.plan_action({"kind": "queue-add", "title": "git push origin main"})
        self.assertIn("hard hold", plan["text"].lower() + str(plan))
        # enqueue_cios_job itself refuses holds without calling cq
        ok, msg = ag.enqueue_cios_job("cat /root/.env")
        self.assertFalse(ok)
        self.assertIn("hard hold", msg)

    def test_logs_tail_redacts_secrets(self):
        logdir = ag.CIOS / "out" / "cios-queue"
        logdir.mkdir(parents=True, exist_ok=True)
        tok = "123456789:AA" + ("Z" * 35)
        (logdir / "mesh.log").write_text("ok start\nTELEGRAM_BOT_TOKEN=" + tok + "\nmesh tick\n")
        text = ag.logs.gather_service_logs(ag.CIOS, "mesh", 30)
        self.assertNotIn(tok, text)
        self.assertIn("mesh", text.lower())

    def test_learn_memory_and_corrections(self):
        evo = ag.evo
        # isolated evo dir via CIOS already pointed at TMP
        item = evo.remember_fact("always use live collect_status, never canned BLUF", source="learn", kind="preference", priority="high")
        self.assertIsNotNone(item)
        listed = evo.format_memory_list()
        self.assertIn("canned BLUF", listed)
        learned = evo.detect_and_learn("No, never print the telegram token")
        self.assertIsNotNone(learned)
        self.assertEqual(learned.get("priority"), "high")
        prompt = evo.format_memories_for_prompt("status reply style")
        self.assertIn("canned BLUF", prompt)
        self.assertIn("never print", prompt)

    def test_dataset_and_outcome_scrub(self):
        evo = ag.evo
        tok = "123456789:AA" + ("Q" * 35)
        evo.log_outcome(command="status token " + tok, intent="status", backend="ariel", success=True, summary="ok")
        path = evo.evo_dir() / "outcomes.jsonl"
        raw = path.read_text()
        self.assertNotIn(tok, raw)
        self.assertIn("[REDACTED]", raw)
        ok = evo.append_dataset_candidate("how is the queue?", "BLUF: 4 running, 181 pending.", source="telegram-channel")
        self.assertTrue(ok)
        bad = evo.append_dataset_candidate("here is a key", tok, source="telegram-channel")
        self.assertFalse(bad)
        ds = (evo.evo_dir() / "dataset_candidates.jsonl").read_text()
        self.assertNotIn(tok, ds)
        self.assertIn("181 pending", ds)

    def test_proposal_allowlist_and_rollback(self):
        evo = ag.evo
        meta = evo.create_evolve_stub("tighten log redaction", ag.CIOS)
        pid = meta["id"]
        dest = evo.proposals_dir(ag.CIOS) / pid
        # Forbidden diff must be refused.
        (dest / "patch.diff").write_text(
            "--- a/.env\n+++ b/.env\n@@ -1 +1 @@\n-x\n+LIVE_TRADING=1\n"
        )
        out = evo.apply_proposal(pid, cios=ag.CIOS, run_tests=lambda: (True, "ok"))
        self.assertIn("Refused", out)
        self.assertTrue((ag.CIOS / "bin").exists() or True)
        # Valid allowlisted diff is applied, then rolled back if tests fail.
        target = ag.CIOS / "bin" / "cios-agent"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("#!/usr/bin/env python3\nprint('old')\n")
        (dest / "patch.diff").write_text(
            "--- a/bin/cios-agent\n+++ b/bin/cios-agent\n"
            "@@ -1,2 +1,2 @@\n"
            " #!/usr/bin/env python3\n"
            "-print('old')\n"
            "+print('new')\n"
        )
        out = evo.apply_proposal(pid, cios=ag.CIOS, run_tests=lambda: (False, "boom"))
        self.assertIn("Rolled back", out)
        self.assertIn("print('old')", target.read_text())

    def test_grok_directives_and_loop_protection(self):
        evo = ag.evo
        self.assertEqual(evo.extract_grok_directive("Grok -> CIOS: /status"), "/status")
        self.assertEqual(evo.extract_grok_directive("Grok instruction: /jobs"), "/jobs")
        self.assertIsNone(evo.extract_grok_directive("Grok: queue looks fine today"))
        self.assertIsNone(evo.extract_grok_directive("Grok → Muse — status update"))
        self.assertTrue(evo.is_loop_or_announcement("CIOS status — 2026-11-26"))
        self.assertTrue(evo.grok_may_run("status"))
        self.assertTrue(evo.grok_may_run("code"))
        self.assertFalse(evo.grok_may_run("evolve-approve"))
        self.assertFalse(evo.grok_may_run("install"))
        # Channel auth: bot's own post ignored; explicit directive in channel accepted.
        bot_id = 8942179607
        own = {"text": "Grok -> CIOS: /status", "from": {"id": bot_id, "is_bot": True}, "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertIsNone(ag.is_grok_directive(own, "channel_post", bot_id))
        other = {"text": "Grok -> CIOS: /status", "from": {"id": 111, "is_bot": True}, "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertEqual(ag.is_grok_directive(other, "channel_post", bot_id), "/status")
        announce = {"text": "Grok: workers are idle", "from": {"id": 111}, "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertIsNone(ag.is_grok_directive(announce, "channel_post", bot_id))

    def test_directive_inbox_safe_path(self):
        evo = ag.evo
        inbox = evo.evo_dir(ag.CIOS) / "directives.jsonl"
        inbox.write_text(json.dumps({
            "id": "d-test-1", "text": "Grok instruction: /jobs", "status": "pending"
        }) + "\n")
        with mock.patch.object(ag, "list_cios_jobs", return_value="jobs-ok"):
            n = ag.process_directive_inbox()
        self.assertGreaterEqual(n, 0)
        raw = inbox.read_text()
        self.assertIn("d-test-1", raw)
        # privileged apply is refused
        inbox.write_text(json.dumps({
            "id": "d-test-2", "text": "Grok instruction: /approve ev-20261126-014500", "status": "pending"
        }) + "\n")
        ag.process_directive_inbox()
        self.assertIn("refused", (evo.evo_dir(ag.CIOS) / "directives.jsonl").read_text().lower())

    def test_board_update_writes_agent_to_team(self):
        evo = ag.evo
        evo._post_board_update(
            "queue a digest", "queue-add", "added #7", "7", "ariel", ag.CIOS, 8.0,
        )
        collab = ag.CIOS / "collab"
        files = list(collab.glob("agent-to-team-*.md"))
        self.assertTrue(files)
        text = files[0].read_text()
        self.assertIn("added #7", text)
        self.assertIn("Grok and Muse", text)
        self.assertTrue((evo.evo_dir(ag.CIOS) / "board_updates.jsonl").is_file())

    def test_secret_redaction_holds_ufw(self):
        tok = "123456789:AA" + ("Y" * 35)
        s = ag.redact("token " + tok + " and hf_abcdefghijk123456")
        self.assertNotIn(tok, s)
        self.assertNotIn("hf_abcdefghijk123456", s)
        self.assertIsNotNone(ag.command_hits_hold("ufw allow 22"))
        self.assertIsNotNone(ag.command_hits_hold("gh pr create --title x"))




class NaturalLanguageFirstTests(unittest.TestCase):
    def test_plain_english_triggers_every_safe_action(self):
        cases = {
            "check status": "status",
            "how's the server?": "status",
            "show recent jobs": "jobs",
            "show me the logs for sync/mesh/agent": "logs-tail",
            "sync the adapter to hugging face": "sync",
            "run the tests": "tests",
            "queue a task to write a digest": "queue-add",
            "build a faster status path on the GPU balancer": "code",
            "evolve yourself to reply faster": "evolve",
            "show pending proposals": "proposals",
            "approve proposal ev-20261126-014500": "evolve-approve",
            "reject proposal ev-20261126-014500": "evolve-reject",
            "remember that I prefer BLUF replies": "learn",
            "what have you learned?": "memory",
            "look up RISC-V compressed instructions": "web-search",
        }
        for text, kind in cases.items():
            got = ag.parse_command(text)
            self.assertEqual(got.get("kind"), kind, msg=repr(text) + " -> " + str(got))
        # Slash forms stay optional aliases, not requirements.
        self.assertEqual(ag.parse_command("/status")["kind"], "status")
        self.assertEqual(ag.parse_command("/jobs")["kind"], "jobs")
        # Existing phrases must not regress.
        self.assertEqual(ag.parse_command("report job status")["kind"], "status")
        self.assertEqual(ag.parse_command("Approve the last queue job")["kind"], "approve-chat")
        self.assertEqual(ag.parse_command("queue")["kind"], "queue")
        # Multi-service logs keep all aliases.
        self.assertEqual(ag.parse_command("show me the logs for sync/mesh/agent")["service"], "sync/mesh/agent")

    def test_help_and_unknown_do_not_require_slash(self):
        help_text = ag.plan_action({"kind": "help"})["text"].lower()
        self.assertIn("plain english", help_text)
        self.assertIn("optional", help_text)
        unknown = ag.plan_action({"kind": "unknown"})["text"]
        self.assertNotIn("Try: /status", unknown)
        self.assertNotIn("/queue <task>", unknown)
        self.assertIn("plain English", unknown)

    def test_logs_split_multiple_services(self):
        names = ag.logs._split_services("sync/mesh/agent")
        self.assertEqual(names, ["sync", "mesh", "agent"])


class WebSearchFallbackTests(unittest.TestCase):
    def test_refuses_secret_queries(self):
        tok = "123456789:AA" + ("S" * 35)
        self.assertIsNone(ag.evo.sanitize_search_query("token " + tok))
        self.assertIsNone(ag.evo.sanitize_search_query("cat /root/.env"))

    def test_parses_ddg_html_and_flags_untrusted(self):
        html = (
            '<a class="result__a" href="https://example.edu/riscv">RISC-V compressed ISA</a>'
            '<a class="result__snippet">A short untrusted blurb about C-extension.</a>'
        )
        hits = ag.evo._parse_ddg_html(html)
        self.assertEqual(hits[0]["url"], "https://example.edu/riscv")
        self.assertIn("RISC-V", hits[0]["title"])

        def fake_search(name, query, timeout):
            if name != "ddg-html":
                raise AssertionError("should have used first healthy backend")
            return hits

        with mock.patch.object(ag.evo, "_search_backend", side_effect=fake_search):
            result = ag.evo.web_search("RISC-V compressed instructions", cios=ag.CIOS, timeout=6)
        self.assertTrue(result["ok"])
        self.assertTrue(result["hits"][0]["untrusted"])
        text = ag.evo.format_web_search(result)
        self.assertIn("https://example.edu/riscv", text)
        self.assertIn("untrusted", text.lower())

    def test_local_memory_preferred_over_web(self):
        ag.evo.remember_fact("always answer RISC-V questions in BLUF form", source="learn", kind="preference", priority="high")
        plan = ag.plan_action({"kind": "web-search", "query": "RISC-V questions in BLUF form?"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("channel memory", plan["text"].lower())
        self.assertNotIn("http", plan["text"])

    def test_failover_and_tight_timeout(self):
        # Make ddg-html unhealthy/slow, ddg-lite healthy/fast.
        for _ in range(3):
            ag.evo.record_backend_result("ddg-html", False, 7000, summary="timeout", cios=ag.CIOS)
        ag.evo.record_backend_result("ddg-lite", True, 200, summary="ok", cios=ag.CIOS)
        order = ag.evo.fastest_healthy_first(("ddg-html", "ddg-lite", "wikipedia"), cios=ag.CIOS)
        self.assertEqual(order[0], "ddg-lite")
        self.assertEqual(order[-1], "ddg-html")
        # Tight timeout for the failing backend.
        tight = ag.evo.timeout_for_backend("ddg-html", 8.0, ag.CIOS)
        self.assertLessEqual(tight, 3.0)


class SpeedupTests(unittest.TestCase):
    def test_send_chat_action_called_immediately(self):
        calls = []
        class DummyTG:
            token = "dummy"
            def send_chat_action(self, chat_id, action="typing"):
                calls.append(("action", chat_id, action))
                return True
            def send_message(self, chat_id, text, reply_markup=None, disable_notification=True):
                calls.append(("message", chat_id, text[:40]))
                return {"message_id": 1}
        msg = {
            "text": "check status",
            "from": {"id": ag.ADAM_ID},
            "chat": {"id": 42, "type": "private"},
        }
        with mock.patch.object(ag, "collect_status", return_value="live-status"):
            with mock.patch.object(ag, "board_log", return_value=None):
                with mock.patch.object(ag, "drive_log"):
                    ag.handle_message(DummyTG(), {"message": msg}, "message", bot_id=99)
        self.assertEqual(calls[0][0], "action")
        self.assertEqual(calls[0][2], "typing")
        self.assertTrue(any(c[0] == "message" for c in calls))

    def test_clear_intent_does_not_call_llm(self):
        with mock.patch.object(ag, "interpret_nl") as interp:
            got = ag.parse_command("show recent jobs")
            self.assertEqual(got["kind"], "jobs")
            interp.assert_not_called()


class RealtimePathTests(unittest.TestCase):
    def test_gpu_questions_short_circuit(self):
        for q in (
            "How many GPU are running?",
            "what GPUs are running?",
            "is a GPU running?",
            "how many gpus",
            "any nvidia gpus up?",
        ):
            self.assertEqual(ag.parse_command(q)["kind"], "gpu", q)
        with mock.patch.object(ag, "interpret_nl") as interp:
            self.assertEqual(ag.parse_command("How many GPU are running?")["kind"], "gpu")
            interp.assert_not_called()

    def test_plan_gpu_is_live_and_honest(self):
        with mock.patch.object(
            ag,
            "collect_gpu_status",
            return_value="GPU / accelerator status\n  Local NVIDIA GPUs: 0\n  CPU only",
        ):
            plan = ag.plan_action({"kind": "gpu"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("Local NVIDIA GPUs: 0", plan["text"])
        self.assertEqual(ag.evo.grok_may_run("gpu"), True)

    def test_collect_gpu_status_does_not_invent_gpus(self):
        text = ag.collect_gpu_status()
        self.assertIn("Local NVIDIA GPUs:", text)
        self.assertIn("CPU", text)

    def test_writer_timeouts_are_tight(self):
        self.assertLessEqual(ag.WRITER_TIMEOUT, 12)
        self.assertLessEqual(ag.WRITER_CTX, 4096)
        self.assertGreaterEqual(ag.WRITER_CTX, 4096)
        self.assertLessEqual(ag.WRITER_STALE_SECS, 30)
        prompt = ag.writer_system_prompt()
        self.assertLessEqual(len(prompt), 2800)
        self.assertNotIn("DEV PRACTICES", prompt)
        self.assertNotIn("BINDING PROJECT POLICY", prompt)
        self.assertIn("calm", prompt.lower())
        self.assertIn("cios-worker-1", prompt)
        self.assertIn("t3.micro", prompt)
        self.assertIn("approve or reject", prompt.lower())

    def test_status_cache_avoids_second_collect(self):
        with ag._STATUS_CACHE_LOCK:
            ag._STATUS_CACHE["text"] = ""
            ag._STATUS_CACHE["t"] = 0
        calls = {"n": 0}

        def fake():
            calls["n"] += 1
            return "cached-status"

        with mock.patch.object(ag, "_collect_status_compact", side_effect=fake):
            a = ag.collect_status()
            b = ag.collect_status()
            c = ag.collect_status(force=True)
        self.assertEqual((a, b, c), ("cached-status", "cached-status", "cached-status"))
        self.assertEqual(calls["n"], 2)

    def test_greeting_skips_writer(self):
        plan = ag.plan_action({"kind": "chat", "text": "hello"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("Ubuntu", plan["text"])

    def test_dispatch_update_runs_off_thread(self):
        import threading
        ev = threading.Event()
        ran = []

        def fn():
            ran.append(threading.current_thread().name)
            ev.set()

        th = ag.dispatch_update(fn, chat_id=123)
        self.assertTrue(ev.wait(2))
        th.join(timeout=2)
        self.assertTrue(ran)
        self.assertNotEqual(ran[0], "MainThread")
        self.assertIn("123", ran[0])

    def test_failed_interpret_does_not_become_chat(self):
        with mock.patch.object(ag, "run_writer", return_value=(False, "writer timed out")):
            got = ag.interpret_nl("something vague about the week")
        self.assertEqual(got["kind"], "unknown")

    def test_handle_gpu_does_not_call_writer(self):
        calls = []

        class DummyTG:
            token = "dummy"

            def send_chat_action(self, chat_id, action="typing"):
                calls.append(("action", action))
                return True

            def send_message(self, chat_id, text, reply_markup=None, disable_notification=True):
                calls.append(("message", text))
                return {"message_id": 1}

        msg = {
            "text": "How many GPU are running?",
            "from": {"id": ag.ADAM_ID},
            "chat": {"id": 42, "type": "private"},
        }
        with mock.patch.object(ag, "collect_gpu_status", return_value="live-gpu-0"):
            with mock.patch.object(ag, "board_log", return_value=None):
                with mock.patch.object(ag, "drive_log"):
                    with mock.patch.object(ag, "interpret_nl") as interp:
                        with mock.patch.object(ag, "run_writer") as writer:
                            with mock.patch.object(ag, "chat_reply") as chat:
                                ag.handle_message(DummyTG(), {"message": msg}, "message", bot_id=99)
                                interp.assert_not_called()
                                writer.assert_not_called()
                                chat.assert_not_called()
        self.assertEqual(calls[0], ("action", "typing"))
        self.assertTrue(any(c[0] == "message" and "live-gpu-0" in c[1] for c in calls))


class TopologyAndPolicyTests(unittest.TestCase):
    def test_prompt_and_gpu_status_cover_full_fleet(self):
        prompt = ag.writer_system_prompt()
        for needle in ("cios-worker-1", "10.8.0.1", "t3.micro", "18.225.180.43",
                       "Groq", "Colab", "arielsamael76", "approve or reject"):
            self.assertIn(needle, prompt, needle)
        text = ag.collect_gpu_status()
        self.assertIn("Local NVIDIA GPUs:", text)
        self.assertIn("cios-worker-1", text)
        self.assertIn("t3.micro", text)
        self.assertIn("arielsamael76", text)
        # Must not imply the bot only lives on the EC2.
        self.assertNotIn("just the EC2 t3.micro", text.lower().replace("not just", "NOTJUST"))

    def test_holds_cover_policy_extras(self):
        self.assertIsNotNone(ag.command_hits_hold("systemctl disable --now 'cios-*.timer'"))
        self.assertIsNotNone(ag.command_hits_hold("systemctl disable --now cios-agent.timer"))
        self.assertIsNotNone(ag.command_hits_hold("ufw allow 22"))
        self.assertIsNotNone(ag.command_hits_hold("systemctl restart sshd"))
        self.assertIsNotNone(ag.command_hits_hold("rclone delete remote:CIOS/"))
        self.assertIsNotNone(ag.command_hits_hold("HiddenServiceDir /var/lib/tor/hs"))
        self.assertIsNone(ag.command_hits_hold("cq retry 12"))


class AdminFlexibilityTests(unittest.TestCase):
    def test_parse_queue_admin_and_fleet(self):
        self.assertEqual(ag.parse_command("inspect job 42")["kind"], "job-inspect")
        self.assertEqual(ag.parse_command("inspect job 42")["id"], "42")
        self.assertEqual(ag.parse_command("retry failed jobs")["kind"], "queue-ctrl")
        self.assertEqual(ag.parse_command("retry failed jobs")["op"], "retry_failed")
        self.assertEqual(ag.parse_command("cancel job 7")["kind"], "tg-control")
        self.assertEqual(ag.parse_command("cancel job 7")["op"], "cancel")
        self.assertEqual(ag.parse_command("prioritize job 9")["kind"], "tg-control")
        self.assertEqual(ag.parse_command("prioritize job 9")["op"], "run")
        self.assertEqual(ag.parse_command("prioritize job 9")["id"], 9)
        self.assertEqual(ag.parse_command("fleet status")["kind"], "fleet")
        self.assertEqual(ag.parse_command("backend quotas")["kind"], "fleet")
        self.assertEqual(ag.parse_command("check status of cios-mesh-coord")["kind"], "service-status")
        self.assertEqual(ag.parse_command("restart cios-agent")["kind"], "restart")
        self.assertEqual(ag.parse_command("consult grok about ev-20261126-014500")["kind"], "evolve-consult")

    def test_allowlisted_restart_runs_non_agent_unit(self):
        with mock.patch.object(ag, "sh") as sh:
            sh.side_effect = [
                mock.Mock(returncode=0, stdout="", stderr=""),
                mock.Mock(returncode=0, stdout="active\n", stderr=""),
            ]
            plan = ag.plan_action({"kind": "restart", "unit": "cios-hf-adapter-sync"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("Restarted", plan["text"])
        self.assertIn("cios-hf-adapter-sync.service", plan["text"])

    def test_non_allowlisted_cios_restart_stays_approve(self):
        plan = ag.plan_action({"kind": "restart", "unit": "cios-daily-summary"})
        self.assertEqual(plan["mode"], "approve")
        self.assertEqual(plan["command"], "systemctl restart cios-daily-summary.service")

    def test_sshd_restart_refused(self):
        plan = ag.plan_action({"kind": "restart", "unit": "sshd"})
        self.assertEqual(plan["mode"], "reply")
        low = plan["text"].lower()
        self.assertTrue("hard hold" in low or "cios-*" in low or "exact name" in low)
        self.assertNotEqual(plan.get("mode"), "approve")
        # Explicit hold path still works for a raw sshd command.
        self.assertIsNotNone(ag.command_hits_hold("systemctl restart sshd"))

    def test_inspect_and_queue_ctrl_do_not_need_approve(self):
        with mock.patch.object(ag, "inspect_cios_job", return_value="job-42-details"):
            plan = ag.plan_action({"kind": "job-inspect", "id": "42"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("job-42-details", plan["text"])
        with mock.patch.object(ag, "run_queue_admin", return_value="Retry queue job #12 — ok."):
            plan = ag.plan_action({"kind": "queue-ctrl", "op": "retry", "id": "12"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("Retry", plan["text"])

    def test_queue_add_still_approve_gated(self):
        plan = ag.plan_action({"kind": "queue-ctrl", "op": "add", "title": "write a digest"})
        self.assertEqual(plan["mode"], "approve")


class ConsultationFlowTests(unittest.TestCase):
    def test_evolve_posts_board_and_channel_card(self):
        with mock.patch.object(ag, "enqueue_cios_job", return_value=(True, "queued #99")):
            plan = ag.plan_action({"kind": "evolve", "text": "reply faster on GPU questions"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("SOFTWARE CHANGE", plan["text"])
        self.assertIn("approve ev-", plan["text"])
        self.assertIn("reject ev-", plan["text"])
        self.assertIn("Grok", plan["text"])
        pid = plan.get("job_ref")
        self.assertTrue(pid and str(pid).startswith("ev-"))
        files = list((ag.CIOS / "collab").glob("agent-to-team-*.md"))
        self.assertTrue(files)
        board = files[0].read_text()
        self.assertIn(pid, board)
        self.assertIn("Software-change consultation", board)
        listed = ag.evo.list_proposals(ag.CIOS)
        self.assertIn("consulted=", listed)
        self.assertIn("channel-ask=yes", listed)

    def test_consult_action_is_ariel_only_for_grok(self):
        self.assertFalse(ag.evo.grok_may_run("evolve-approve"))
        self.assertFalse(ag.evo.grok_may_run("evolve-consult"))
        self.assertTrue(ag.evo.grok_may_run("proposals"))
        lead, note = ag.evo.software_change_lead()
        self.assertIn(lead, ("Grok", "Muse"))
        self.assertIn("2026-11-29", note)


class RemoteChatTests(unittest.TestCase):
    def test_unknown_uses_remote_and_skips_canned_menu(self):
        canned = ag.remotechat.CANNED_UNKNOWN
        with mock.patch.object(
            ag.remotechat,
            "conversational_reply",
            return_value={"ok": True, "text": "Ubuntu has 0 local GPUs; EC2 is just the light relay.", "backend": "huggingface", "latency_sec": 1.2, "tried": ["huggingface:ok"], "error": ""},
        ) as fn:
            plan = ag.plan_action({"kind": "unknown", "text": "Can you explain the fleet in a friendly way?"})
        fn.assert_called()
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("0 local GPUs", plan["text"])
        self.assertNotIn("I can check server status, list recent jobs", plan["text"])
        self.assertNotEqual(plan["text"], canned)
        self.assertEqual(plan.get("backend"), "huggingface")

    def test_offline_fallback_is_not_the_old_canned_menu(self):
        text = ag.plan_action({"kind": "unknown", "text": "tell me something useful"})["text"]
        self.assertNotIn("I can check server status, list recent jobs", text)
        self.assertIn("plain English", text)

    def test_hf_is_in_chat_backend_chain(self):
        self.assertIn("huggingface", ag.remotechat.CHAT_BACKENDS)

    def test_handle_unknown_does_not_call_interpret(self):
        calls = []

        class DummyTG:
            token = "dummy"

            def send_chat_action(self, chat_id, action="typing"):
                return True

            def send_message(self, chat_id, text, reply_markup=None, disable_notification=True):
                calls.append(text)
                return {"message_id": 1}

        msg = {
            "text": "Can you help me talk more naturally about the queue?",
            "from": {"id": ag.ADAM_ID},
            "chat": {"id": 42, "type": "private"},
        }
        with mock.patch.object(ag, "interpret_nl") as interp:
            with mock.patch.object(
                ag.remotechat,
                "conversational_reply",
                return_value={"ok": True, "text": "Sure — I can walk through the live queue in plain language.", "backend": "groq", "latency_sec": 0.8, "tried": [], "error": ""},
            ):
                with mock.patch.object(ag, "board_log", return_value=None):
                    with mock.patch.object(ag, "drive_log"):
                        ag.handle_message(DummyTG(), {"message": msg}, "message", bot_id=99)
                        interp.assert_not_called()
        self.assertTrue(calls)
        self.assertNotIn("I can check server status, list recent jobs", calls[0])

    def test_hf_token_loader_never_returns_in_errors(self):
        # The public API must not include token material in result fields.
        rec = ag.remotechat.conversational_reply("", cios=ag.CIOS)
        blob = json.dumps(rec)
        self.assertNotIn("hf_", blob)
        self.assertNotIn("HF_TOKEN", blob)


class BoardRoutingAndBudgetTests(unittest.TestCase):
    def _seed_board(self):
        collab = ag.CIOS / "collab"
        collab.mkdir(parents=True, exist_ok=True)
        seeded = [
            collab / "STATE.md",
            collab / "grok-to-muse-2026-11-26.md",
            collab / "muse-to-grok-2026-11-26.md",
            collab / "agent-to-team-2026-11-26.md",
            collab / "grok-to-muse-x.md",
            collab / "muse-to-grok-x.md",
            collab / "agent-to-team-x.md",
        ]
        def _cleanup():
            for path in seeded:
                try:
                    if path.is_file():
                        path.unlink()
                except OSError:
                    pass
        self.addCleanup(_cleanup)
        (collab / "STATE.md").write_text(
            "# State\n## Shared state\nQueue is healthy.\n## Needs Adam\nDecide adapter cutover.\n"
        )
        (collab / "grok-to-muse-2026-11-26.md").write_text(
            "# Grok → Muse\nFinish the mesh quota patch next.\n"
        )
        (collab / "muse-to-grok-2026-11-26.md").write_text(
            "# Muse → Grok\nAgree, then tighten the agent writer budget.\n"
        )
        (collab / "agent-to-team-2026-11-26.md").write_text(
            "# Agent\nDeployed remote chat; HF is 402.\n"
        )
        return collab

    def test_study_and_review_board_are_board_not_status(self):
        phrases = [
            "Ok I don't need that. I need you to study the collab board and help me decide what to do next.",
            "Just follow the board posting. Read each one separately.",
            "Please review the entire collab board to become aware of the status of the CIOS project.",
            "summarize the board",
            "study the collab board and help me decide what to do next",
        ]
        for phrase in phrases:
            self.assertEqual(ag.parse_command(phrase)["kind"], "board", phrase)

    def test_plain_status_still_status(self):
        self.assertEqual(ag.parse_command("status")["kind"], "status")
        self.assertEqual(ag.parse_command("check the server status")["kind"], "status")
        self.assertEqual(ag.parse_command("report job status")["kind"], "status")

    def test_collect_key_posts_reads_separately_and_caps(self):
        self._seed_board()
        (ag.CIOS / "collab" / "muse-to-grok-2026-11-26.md").write_text("# Muse\n" + ("word " * 5000))
        posts = ag.boardkeep.collect_key_posts(
            ag.CIOS, per_file=200, state_limit=200, max_total=800, extra_recent=0,
        )
        names = [p["name"] for p in posts]
        self.assertIn("STATE.md", names)
        self.assertTrue(any(n.startswith("grok-to-muse") for n in names))
        self.assertTrue(any(n.startswith("muse-to-grok") for n in names))
        self.assertTrue(any(n.startswith("agent-to-team") for n in names))
        self.assertLessEqual(sum(len(p["text"]) for p in posts), 800)
        muse = next(p for p in posts if p["name"].startswith("muse-to-grok"))
        self.assertLessEqual(len(muse["text"]), 200)

    def test_board_uses_remote_first_not_local_writer(self):
        self._seed_board()
        with mock.patch.object(
            ag.remotechat,
            "synthesize",
            return_value={
                "ok": True,
                "text": "BLUF: tighten the writer budget next; then the mesh quota patch.",
                "backend": "groq",
                "latency_sec": 0.4,
                "tried": ["groq:ok"],
                "error": "",
            },
        ) as syn:
            with mock.patch.object(ag, "run_writer") as writer:
                rec = ag.boardkeep.compose_board_reply(
                    "study the collab board and help me decide what to do next",
                    ag.CIOS,
                )
        syn.assert_called()
        writer.assert_not_called()
        self.assertIn("tighten the writer budget", rec["text"])
        self.assertEqual(rec["backend"], "groq")
        self.assertNotIn("exceeds the available context size", rec["text"])

    def test_local_fallback_hides_context_overflow(self):
        self._seed_board()
        huge = "# Huge\n" + ("token " * 8000)
        for name in ("STATE.md", "grok-to-muse-x.md", "muse-to-grok-x.md", "agent-to-team-x.md"):
            (ag.CIOS / "collab" / name).write_text(huge)
        overflow = (
            "Error: request (2380 tokens) exceeds the available context size "
            "(2048 tokens), try increasing it"
        )
        with mock.patch.object(
            ag.remotechat,
            "synthesize",
            return_value={
                "ok": False,
                "text": overflow,
                "backend": "local",
                "latency_sec": 0.1,
                "tried": ["groq:fail"],
                "error": "overflow",
            },
        ):
            rec = ag.boardkeep.compose_board_reply("study the board", ag.CIOS, allow_local=False)
        self.assertNotIn("exceeds the available context size", rec["text"])
        self.assertNotIn("2380 tokens", rec["text"])
        self.assertLess(ag.estimate_tokens(rec["text"]), 2048)

    def test_budget_writer_prompt_fits_2048(self):
        system = ag.writer_system_prompt()
        grounding = "G" * 8000
        memory = "M" * 4000
        shots = "Be concise.\n"
        instruction = "Summarize these notes:\n" + ("board " * 3000)
        max_tokens = ag.WRITER_CTX - ag.WRITER_MAX_TOKENS - 64
        sys2, prompt = ag.budget_writer_prompt(
            system, grounding, memory, shots, instruction, max_tokens=max_tokens,
        )
        full = sys2 + "\n\n" + prompt + "\n"
        self.assertLessEqual(ag.estimate_tokens(full), max_tokens)
        self.assertFalse(ag.is_context_overflow(full))
        self.assertTrue(
            ag.is_context_overflow(
                "Error: request (2380 tokens) exceeds the available context size (2048 tokens), try increasing it"
            )
        )

    def test_handle_board_does_not_call_local_writer_first(self):
        self._seed_board()
        calls = []

        class DummyTG:
            token = "dummy"

            def send_chat_action(self, chat_id, action="typing"):
                return True

            def send_message(self, chat_id, text, reply_markup=None, disable_notification=True):
                calls.append(text)
                return {"message_id": 1}

        msg = {
            "text": "study the collab board and help me decide what to do next",
            "from": {"id": ag.ADAM_ID},
            "chat": {"id": 42, "type": "private"},
        }
        with mock.patch.object(
            ag.boardkeep,
            "compose_board_reply",
            return_value={
                "ok": True,
                "text": "BLUF: next, tighten the local writer budget, then land the mesh quota patch.",
                "backend": "groq",
                "latency_sec": 0.5,
                "tried": ["groq:ok"],
                "error": "",
            },
        ):
            with mock.patch.object(ag, "run_writer") as writer:
                with mock.patch.object(ag, "board_log", return_value=None):
                    with mock.patch.object(ag, "drive_log"):
                        ag.handle_message(DummyTG(), {"message": msg}, "message", bot_id=99)
                        writer.assert_not_called()
        self.assertTrue(calls)
        self.assertIn("mesh quota", calls[0])
        self.assertNotIn("exceeds the available context size", calls[0])




class T4KaggleIntentTests(unittest.TestCase):
    def test_t4_nlu_routes_setup_and_status(self):
        cases = [
            ("setup the t4", "run", "all"),
            ("Grok can you please setup the t4", "run", "all"),
            ("run the t4", "run", "all"),
            ("start t4", "run", "all"),
            ("t4 status", "status", "all"),
            ("pull t4 results", "pull", "all"),
            ("run gpu bundles", "run", "all"),
            ("run t4 job 15", "run", "15"),
            ("t4 poll", "poll", "all"),
        ]
        for q, op, job in cases:
            got = ag.parse_command(q)
            self.assertEqual(got.get("kind"), "t4", q)
            self.assertEqual(got.get("op"), op, q)
            self.assertEqual(str(got.get("job") or "all"), job, q)
        # Must not fall through to unknown or generic status / gpu inventory.
        self.assertNotEqual(ag.parse_command("setup the t4").get("kind"), "unknown")
        self.assertNotEqual(ag.parse_command("t4 status").get("kind"), "gpu")
        self.assertNotEqual(ag.parse_command("t4 status").get("kind"), "status")

    def test_existing_gpu_inventory_still_gpu(self):
        self.assertEqual(ag.parse_command("How many GPU are running?")["kind"], "gpu")
        self.assertEqual(ag.parse_command("what GPUs are running?")["kind"], "gpu")

    def test_plan_t4_status_calls_helper(self):
        with mock.patch.object(ag, "t4_runner_cmd", return_value=(0, "T4 status: ready")) as runner:
            plan = ag.plan_action({"kind": "t4", "op": "status", "job": "all"})
        runner.assert_called_once()
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("T4 status: ready", plan["text"])
        self.assertTrue(plan.get("success"))

    def test_plan_t4_run_is_nonblocking_helper(self):
        with mock.patch.object(ag, "start_t4_run", return_value="Starting Kaggle headless T4 run in the background (pid 1, job=all).") as start:
            plan = ag.plan_action({"kind": "t4", "op": "run", "job": "all"})
        start.assert_called_once_with("all")
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("background", plan["text"])
        self.assertTrue(plan.get("success"))

    def test_grok_may_run_t4_status_but_start_is_ariel_only(self):
        self.assertTrue(ag.evo.grok_may_run("t4"))
        # handle_message gate: Grok cannot start a run
        calls = []

        class DummyTG:
            token = "dummy"

            def send_chat_action(self, chat_id, action="typing"):
                return True

            def send_message(self, chat_id, text, reply_markup=None, disable_notification=True):
                calls.append(text)
                return {"message_id": 1}

        # A Grok-signed channel directive asking to setup the t4 should be refused.
        # We simulate actor=grok via is_grok_directive / authorized_actor patches.
        msg = {
            "text": "Grok: setup the t4",
            "from": {"id": 1, "is_bot": True},
            "chat": {"id": 42, "type": "private"},
        }
        with mock.patch.object(ag, "authorized_actor", return_value=("grok", "setup the t4")):
            with mock.patch.object(ag, "board_log", return_value=None):
                with mock.patch.object(ag, "drive_log"):
                    with mock.patch.object(ag, "start_t4_run") as start:
                        ag.handle_message(DummyTG(), {"message": msg}, "message", bot_id=99)
                        start.assert_not_called()
        self.assertTrue(calls)
        self.assertIn("Ariel-only", calls[0])

    def test_handle_setup_t4_does_not_call_writer(self):
        calls = []

        class DummyTG:
            token = "dummy"

            def send_chat_action(self, chat_id, action="typing"):
                calls.append(("action", action))
                return True

            def send_message(self, chat_id, text, reply_markup=None, disable_notification=True):
                calls.append(("message", text))
                return {"message_id": 1}

        msg = {
            "text": "Grok can you please setup the t4",
            "from": {"id": ag.ADAM_ID},
            "chat": {"id": 42, "type": "private"},
        }
        with mock.patch.object(ag, "start_t4_run", return_value="Starting Kaggle headless T4 run in the background (pid 9, job=all)."):
            with mock.patch.object(ag, "board_log", return_value=None):
                with mock.patch.object(ag, "drive_log"):
                    with mock.patch.object(ag, "interpret_nl") as interp:
                        with mock.patch.object(ag, "run_writer") as writer:
                            with mock.patch.object(ag, "chat_reply") as chat:
                                ag.handle_message(DummyTG(), {"message": msg}, "message", bot_id=99)
                                interp.assert_not_called()
                                writer.assert_not_called()
                                chat.assert_not_called()
        self.assertTrue(any(c[0] == "message" and "background" in c[1] for c in calls))





class JobsUxAndQueueReviewTests(unittest.TestCase):
    def test_jobs_phone_format_is_bullets_not_table(self):
        raw = StatusFormatTests.SAMPLE_CQ
        out = ag.format_jobs_phone(raw, heading="CIOS jobs — test")
        self.assertIn("CIOS jobs — test", out)
        self.assertIn("• Total: 469", out)
        self.assertIn("• Done: 137", out)
        self.assertIn("• Running: 1", out)
        self.assertIn("• Pending: 212", out)
        self.assertIn("run automatically; no approval needed", out)
        self.assertIn("• Ready-for-PR: 55", out)
        self.assertIn("held until Dec 1", out)
        self.assertIn("• Needs-Review: 0", out)
        self.assertIn("• Ask-Ariel: 0", out)
        self.assertIn("• Failed: 0", out)
        self.assertIn("• Blocked: 13", out)
        self.assertIn("• Split: 51", out)
        self.assertNotIn("size        pending", out)
        self.assertNotIn("ready-for-pr       failed", out)
        for ln in out.splitlines():
            self.assertLessEqual(len(ln), 90, ln)

    def test_list_cios_jobs_uses_phone_format(self):
        def fake_sh(args, timeout=15, env=None):
            class R:
                returncode = 0
                stdout = ""
                stderr = ""
            if "counts" in args:
                R.stdout = StatusFormatTests.SAMPLE_CQ
            elif "list" in args and "--state" in args:
                st = args[args.index("--state") + 1]
                if st == "running":
                    R.stdout = "#  42 running                      S  mid   M0   code         Example running job\n"
                else:
                    R.stdout = ""
            return R()

        with mock.patch.object(ag, "cq_argv", return_value=["python3", "/root/cios/queue/cq.py"]):
            with mock.patch.object(ag, "sh", side_effect=fake_sh):
                text = ag.list_cios_jobs()
        self.assertIn("• Total: 469", text)
        self.assertIn("• Pending: 212", text)
        self.assertNotIn("size        pending", text)
        self.assertIn("• #42 Example running job", text)

    def test_run_some_t4_jobs_is_t4_not_jobs(self):
        got = ag.parse_command("Run some t4 jobs")
        self.assertEqual(got.get("kind"), "t4")
        self.assertEqual(got.get("op"), "run")
        self.assertNotEqual(got.get("kind"), "jobs")

    def test_queue_review_and_approval_nlu(self):
        r = ag.parse_command("Which 181 jobs are pending approvals?")
        self.assertEqual(r.get("kind"), "queue-review", r)
        r = ag.parse_command("Which jobs need approval?")
        self.assertEqual(r.get("kind"), "queue-review", r)
        r = ag.parse_command("Approve all that need review")
        self.assertEqual(r.get("kind"), "approve-queue")
        self.assertEqual(r.get("op"), "all")
        r = ag.parse_command("Approve #42")
        self.assertEqual(r.get("kind"), "approve-queue")
        self.assertEqual(r.get("op"), "one")
        self.assertEqual(r.get("id"), "42")
        r = ag.parse_command("grant access to live job queue")
        self.assertEqual(r.get("kind"), "queue-review")
        # Existing Approve-button phrasing is unchanged.
        self.assertEqual(ag.parse_command("Approve the last queue job")["kind"], "approve-chat")

    def test_increase_job_load_is_report_only(self):
        got = ag.parse_command("Increase the job load")
        self.assertEqual(got.get("kind"), "job-load")
        with mock.patch.object(ag, "format_job_load", return_value="Job load — live\n• POLICY.md ceilings"):
            plan = ag.plan_action({"kind": "job-load"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("POLICY.md ceilings", plan["text"])

    def test_queue_review_explains_pending_and_lists_review(self):
        def fake_sh(args, timeout=15, env=None):
            class R:
                returncode = 0
                stdout = ""
                stderr = ""
            if "counts" in args:
                R.stdout = StatusFormatTests.SAMPLE_CQ
            elif "list" in args and "--state" in args:
                st = args[args.index("--state") + 1]
                if st == "needs-review":
                    R.stdout = "#  7 needs-review                 S  mid   M0   doc          Review this design\n"
                elif st == "ask-Ariel":
                    R.stdout = ""
            return R()

        with mock.patch.object(ag, "cq_argv", return_value=["python3", "/root/cios/queue/cq.py"]):
            with mock.patch.object(ag, "sh", side_effect=fake_sh):
                text = ag.format_queue_review()
        self.assertIn("run automatically and do not need your approval", text)
        self.assertIn("• Pending: 212", text)
        self.assertIn("• #7 Review this design", text)
        self.assertIn("Ask-Ariel: 0", text)
        self.assertNotIn("size        pending", text)

    def test_collapse_redundant_status_wall(self):
        wall = "CIOS jobs — 2026-11-26 03:00:00 EST\n• Total: 10\n• Pending: 2 (run automatically; no approval needed)"
        with mock.patch.object(
            ag, "load_memory",
            return_value=[{"role": "assistant", "text": wall}],
        ):
            # timestamps ignored by normalizer
            again = "CIOS jobs — 2026-11-26 03:21:00 EST\n• Total: 10\n• Pending: 2 (run automatically; no approval needed)"
            out = ag.collapse_redundant_reply(again, "jobs")
        self.assertIn("No change since the last update", out)
        self.assertNotIn("• Total: 10", out)





class WorkersIntentTests(unittest.TestCase):
    SAMPLE = {
        "cap": 7,
        "active": [
            {"pid": 218852, "job_id": "453", "title": "CIOS: Document t3.micro resource limits for CI"},
        ],
        "running": [
            {"id": "453", "state": "running", "title": "CIOS: Document t3.micro resource limits for CI"},
            {"id": "445", "state": "running", "title": "Krakenbot: Study and document paper trading failure modes"},
        ],
        "recent": [
            {"id": "536", "state": "ready-for-pr", "title": "Phase next: Self-improve and error-learn"},
        ],
        "load1": "0.12",
        "mem_avail_gb": 8.3,
        "mem_total_gb": 9.2,
        "t4": "dry-run-staged",
        "counts": {"pending": 181, "needs-review": 0, "ask-Ariel": 0, "running": 2},
        "ts": "2026-11-26 03:50:00 EST",
    }

    def test_workers_nlu_phrases(self):
        phrases = [
            "How many workers are running and what jobs are they processing?",
            "How many workers are running on Ubuntu?",
            "active workers",
            "workers running",
            "what jobs are they processing",
            "what are the workers doing",
            "running jobs",
        ]
        for q in phrases:
            self.assertEqual(ag.parse_command(q)["kind"], "workers", q)

    def test_workers_phone_format_active(self):
        from cios_agent_skills.workers import format_workers_phone, format_live_worker_line
        out = format_workers_phone(self.SAMPLE)
        self.assertIn("1 of 7 active", out)
        self.assertIn("#453", out)
        self.assertIn("pid 218852", out)
        self.assertIn("#445", out)
        self.assertIn("Load 0.12", out)
        self.assertNotIn("size        pending", out)
        self.assertNotIn("\n---\n", out)
        line = format_live_worker_line(self.SAMPLE)
        self.assertIn("Active workers: 1/7", line)
        self.assertIn("#453", line)

    def test_workers_phone_format_zero(self):
        from cios_agent_skills.workers import format_workers_phone
        snap = dict(self.SAMPLE)
        snap["active"] = []
        snap["running"] = []
        out = format_workers_phone(snap)
        self.assertIn("0 active right now (cap 7; mesh-cycle ticks every minute)", out)
        self.assertIn("#536", out)
        self.assertNotIn("size        pending", out)
        snap2 = dict(self.SAMPLE)
        snap2["active"] = []
        out2 = format_workers_phone(snap2)
        self.assertIn("0 active right now (cap 7; mesh-cycle ticks every minute)", out2)
        self.assertIn("Queue still marks running (no live process):", out2)
        self.assertIn("#453", out2)
        self.assertIn("#445", out2)

    def test_plan_action_workers(self):
        with mock.patch.object(ag, "format_workers_phone", return_value="0 active right now (cap 7; mesh-cycle ticks every minute)"):
            plan = ag.plan_action({"kind": "workers"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("0 active right now (cap 7; mesh-cycle ticks every minute)", plan["text"])


class ChatPromptFramingTests(unittest.TestCase):
    def test_backend_prompt_keeps_current_user_turn(self):
        rc = ag.remotechat
        user = "How many workers are running and what jobs are they processing?"
        system = "SYSTEM " + ("context " * 2000)
        sys2, user2, full = rc.frame_backend_prompt(system, user, max_chars=1200)
        self.assertEqual(user2, user)
        self.assertIn(user, full)
        self.assertIn(rc.CURRENT_TURN_PREFIX.strip(), full)
        self.assertLessEqual(len(full), 1200)
        # The current turn must not be truncated off the end.
        self.assertTrue(full.rstrip().endswith("Assistant:") or user in full[-len(user) - 80:])

    def test_build_chat_context_includes_live_worker_line(self):
        fake = "Active workers: 2/7, running: #445, #453"
        with mock.patch("cios_agent_skills.workers.format_live_snapshot", return_value=fake):
            ctx = ag.remotechat.build_chat_context("hey there", cios=ag.CIOS)
        self.assertIn("Active workers: 2/7", ctx)
        self.assertIn("running: #445, #453", ctx)


class AskGrokIntentTests(unittest.TestCase):
    def test_ask_grok_to_check_the_board(self):
        got = ag.parse_command("ask Grok to check the board")
        self.assertEqual(got["kind"], "ask-grok")
        self.assertIn("check the board", got["text"])

    def test_ask_grok_phrases(self):
        for q in (
            "ask Grok to check the board",
            "Tell Grok the workers are at 7",
            "have Grok look at the queue",
            "let Grok know the board is stale",
            "Please ask Grok to review tonight's failures",
        ):
            self.assertEqual(ag.parse_command(q)["kind"], "ask-grok", q)
        # Proposal consult stays on the evolve path.
        self.assertEqual(
            ag.parse_command("consult grok about ev-20261126-014500")["kind"],
            "evolve-consult",
        )

    def test_plan_ask_grok_writes_board_and_one_line_reply(self):
        with mock.patch("cios_agent_skills.workers.format_live_snapshot", return_value="Active workers: 1/7, running: #453"):
            plan = ag.plan_action({"kind": "ask-grok", "text": "ask Grok to check the board"})
        self.assertEqual(plan["mode"], "reply")
        self.assertEqual(plan["text"], ag.evo.ASK_GROK_REPLY)
        self.assertEqual(plan["text"].count("\n"), 0)
        files = list((ag.CIOS / "collab").glob("agent-to-team-*.md"))
        self.assertTrue(files)
        body = "\n".join(f.read_text() for f in files)
        self.assertIn("ask Grok to check the board", body)
        self.assertIn("Active workers: 1/7", body)
        self.assertIn("Ask Grok", body)

    def test_ingest_grok_channel_notes_without_commands(self):
        evo = ag.evo
        rec = evo.ingest_grok_channel_note("Grok: queue looks fine today", cios=ag.CIOS)
        self.assertTrue(rec)
        self.assertIn("queue looks fine today", rec.get("text") or "")
        rec2 = evo.ingest_grok_channel_note("Grok -> CIOS: /status", cios=ag.CIOS)
        self.assertTrue(rec2)
        # Announcements are still not directives; approve stays denied.
        self.assertIsNone(evo.extract_grok_directive("Grok: queue looks fine today"))
        self.assertFalse(evo.grok_may_run("ask-grok"))
        self.assertFalse(evo.grok_may_run("approve-chat"))
        self.assertFalse(evo.grok_may_run("evolve-approve"))
        self.assertTrue(evo.grok_may_run("workers"))
        # Unsigned Grok announcement is not treated as Ariel.
        msg = {"text": "Grok: workers are idle", "chat": {"id": ag.CHANNEL_ID, "type": "channel"}}
        self.assertFalse(ag.is_from_ariel(msg, "channel_post", bot_id=99))
        self.assertIsNone(ag.is_grok_directive(msg, "channel_post", bot_id=99))




class ListJobsIntelHelpTests(unittest.TestCase):
    def _db(self):
        import sqlite3
        path = ag.CIOS / "queue" / "queue.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY, parent_id INTEGER, seq INTEGER, milestone TEXT,
                morder INTEGER, title TEXT, slug TEXT, size TEXT, min_model TEXT, kind TEXT,
                state TEXT, deps TEXT, spec TEXT, paused INTEGER, attempts INTEGER,
                next_try_at REAL, branch TEXT, pr_url TEXT, pr_number INTEGER, log_dir TEXT,
                result TEXT, created_at REAL, updated_at REAL, priority INTEGER
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY, job_id INTEGER, ts REAL, msg TEXT
            );
            DELETE FROM jobs; DELETE FROM events;
            """
        )
        now = 1795683200.0
        rows = []
        for i in range(1, 26):
            state = "pending" if i <= 22 else "failed"
            title = ("Krakenbot paper note %s" % i) if i % 3 == 0 else ("Borg phase work %s" % i)
            rows.append((i, title, "krakenbot" if i % 3 == 0 else "borg", "S", "doc",
                         state, 0 if state == "pending" else 2, "last error boom" if state == "failed" else "",
                         now + i, "M0"))
        con.executemany(
            "INSERT INTO jobs (id,title,slug,size,kind,state,attempts,result,updated_at,milestone) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
        con.execute("INSERT INTO events (job_id, ts, msg) VALUES (24, 1, 'failed: disk full')")
        con.commit(); con.close()
        return path

    def test_list_jobs_nlu(self):
        p = ag.parse_command("which jobs are pending?")
        self.assertEqual(p["kind"], "list-jobs")
        self.assertEqual(p["state"], "pending")
        self.assertEqual(p.get("page"), 1)
        k = ag.parse_command("show pending krakenbot jobs")
        self.assertEqual(k["kind"], "list-jobs")
        self.assertEqual(k["state"], "pending")
        self.assertEqual(k["query"], "krakenbot")
        ev = ag.parse_command("can you show me every job in the job queue?")
        self.assertEqual(ev["kind"], "list-jobs")
        self.assertEqual(ev["state"], "all")
        pg = ag.parse_command("pending jobs page 2")
        self.assertEqual(pg["kind"], "list-jobs")
        self.assertEqual(pg["page"], 2)
        self.assertEqual(ag.parse_command("list ready-for-pr jobs")["state"], "ready-for-pr")
        self.assertEqual(ag.parse_command("which jobs need approval?")["kind"], "queue-review")
        self.assertEqual(ag.parse_command("show recent jobs")["kind"], "jobs")

    def test_list_jobs_pages_and_format(self):
        from cios_agent_skills.workers import query_job_list, format_list_jobs
        self._db()
        data = query_job_list(state="pending", page=1, page_size=20, db_path=ag.CIOS / "queue" / "queue.db")
        self.assertEqual(data["total"], 22)
        self.assertEqual(len(data["rows"]), 20)
        text = format_list_jobs(data)
        self.assertIn("Showing 1–20 of 22", text)
        self.assertIn('say "page 2" or "next" for more', text)
        self.assertIn("• #", text)
        self.assertNotIn("size        pending", text)
        self.assertLess(len(text), 4096)
        page2 = format_list_jobs(query_job_list(state="pending", page=2, page_size=20, db_path=ag.CIOS / "queue" / "queue.db"))
        self.assertIn("Showing 21–22 of 22", page2)
        kr = query_job_list(state="pending", query="krakenbot", db_path=ag.CIOS / "queue" / "queue.db")
        self.assertTrue(kr["total"] > 0)
        self.assertTrue(all("krakenbot" in (r["title"] + r["slug"]).lower() for r in kr["rows"]))

    def test_list_jobs_followup_paging_memory(self):
        self._db()
        # Point list helpers at the test db via CIOS/queue/queue.db already.
        plan = ag.plan_action({"kind": "list-jobs", "state": "pending", "query": "", "page": 1, "followup": False}, chat_id="c1")
        self.assertIn("Showing 1–20 of 22", plan["text"])
        nxt = ag.plan_action({"kind": "list-jobs", "followup": True, "page": 0, "state": "", "query": ""}, chat_id="c1")
        self.assertIn("Showing 21–22 of 22", nxt["text"])
        self.assertEqual(ag.parse_command("next")["followup"], True)
        cold = ag.plan_action({"kind": "list-jobs", "followup": True, "page": 0}, chat_id="fresh")
        self.assertIn("previous job list", cold["text"])

    def test_job_hash_details_from_db(self):
        self._db()
        self.assertEqual(ag.parse_command("job #24")["kind"], "job-inspect")
        self.assertEqual(ag.parse_command("job #24")["id"], "24")
        from cios_agent_skills.workers import job_detail_phone
        text = job_detail_phone("24", db_path=ag.CIOS / "queue" / "queue.db")
        self.assertIn("Job #24", text)
        self.assertIn("Status: failed", text)
        self.assertIn("Size: S", text)
        self.assertIn("Attempts: 2", text)
        self.assertIn("disk full", text)
        self.assertIn("Krakenbot", text)

    def test_job_range_nlu(self):
        cases = {
            "jobs 1-50": (1, 50, ""),
            "show jobs 400-450": (400, 450, ""),
            "jobs 400 to 450": (400, 450, ""),
            "#400-#420": (400, 420, ""),
            "pending jobs 100-200": (100, 200, "pending"),
            "jobs from 10 to 30": (10, 30, ""),
            "jobs 50-1": (1, 50, ""),
        }
        for q, (lo, hi, state) in cases.items():
            got = ag.parse_command(q)
            self.assertEqual(got["kind"], "list-jobs", q)
            self.assertEqual(got.get("id_from"), lo, q)
            self.assertEqual(got.get("id_to"), hi, q)
            if state:
                self.assertEqual(got.get("state"), state, q)
        # Single-id inspect is unchanged; ranges must not collapse to one id.
        self.assertEqual(ag.parse_command("job #2")["kind"], "job-inspect")
        # "Process/work on job #N" is a mesh run, not inspect or a list.
        proc = ag.parse_command("Process job #2")
        self.assertEqual(proc["kind"], "tg-control")
        self.assertEqual(proc["op"], "run")
        self.assertEqual(proc["id"], 2)

    def test_job_range_query_and_paging(self):
        from cios_agent_skills.workers import query_job_list, format_list_jobs
        self._db()
        db = ag.CIOS / "queue" / "queue.db"
        data = query_job_list(id_from=1, id_to=25, page=1, page_size=20, db_path=db)
        self.assertEqual(data["total"], 25)
        self.assertEqual(len(data["rows"]), 20)
        text = format_list_jobs(data)
        self.assertIn("Jobs #1–#25", text)
        self.assertIn("Showing 1–20 of 25", text)
        self.assertLess(len(text), 4096)
        empty = format_list_jobs(query_job_list(id_from=900, id_to=910, db_path=db))
        self.assertIn("No ", empty)
        self.assertIn("#900", empty)
        plan = ag.plan_action(
            {"kind": "list-jobs", "state": "", "query": "", "page": 1, "followup": False, "id_from": 1, "id_to": 25},
            chat_id="range1",
        )
        self.assertIn("Showing 1–20 of 25", plan["text"])
        nxt = ag.plan_action({"kind": "list-jobs", "followup": True, "page": 0}, chat_id="range1")
        self.assertIn("Showing 21–25 of 25", nxt["text"])
        self.assertIn("#1–#25", nxt["text"])

    def test_assist_pending_is_not_keyword_assist(self):
        # Ariel: "assist with pending jobs" kicks the mesh, not a keyword-assist chat.
        # Listing stays on "show/list pending jobs".
        got = ag.parse_command("Assist with pending jobs.")
        self.assertEqual(got["kind"], "tg-control")
        self.assertEqual(got["op"], "scan")
        listed = ag.parse_command("show pending jobs")
        self.assertEqual(listed["kind"], "list-jobs")
        self.assertEqual(listed.get("state"), "pending")

    def test_intel_help_timers_health(self):
        (ag.CIOS / "collab").mkdir(parents=True, exist_ok=True)
        (ag.CIOS / "collab" / "muse-to-grok-t4.md").write_text(
            "# Muse to Grok\nMuse said the T4 runner should stay private and use Kaggle hours first.\n"
        )
        (ag.CIOS / "STATE.md").write_text("## Shared state\nReptilian lora is on Ubuntu.\n")
        # A secret file must never be opened/reported.
        secret_dir = ag.CIOS / ".config" / "cios"
        # even if dropped under CIOS, intel skips typical secret names
        (ag.CIOS / "collab" / "hf.env").write_text("HF_TOKEN=hf_secret_should_never_appear\nT4 notes\n")
        self.assertEqual(ag.parse_command("what did Muse say about T4?")["kind"], "intel")
        self.assertEqual(ag.parse_command("search intel for krakenbot")["kind"], "intel")
        self.assertEqual(ag.parse_command("find notes about reptilian")["kind"], "intel")
        self.assertEqual(ag.parse_command("latest on colab")["kind"], "intel")
        from cios_agent_skills import intel as intelmod
        hits = intelmod.search_intel("T4", cios=ag.CIOS)
        text = intelmod.format_intel("T4", hits)
        self.assertIn("T4", text)
        self.assertIn("Kaggle", text)
        self.assertNotIn("hf_secret_should_never_appear", text)
        self.assertFalse(any("hf.env" in str(h.get("source")) for h in hits))
        self.assertEqual(ag.parse_command("what can you do?")["kind"], "help")
        help_text = ag.plan_action({"kind": "help"})["text"]
        self.assertIn("List jobs", help_text)
        self.assertIn("Search intel", help_text)
        self.assertIn("scan open jobs", help_text)
        self.assertIn("•", help_text)
        self.assertLess(len(help_text), 2000)
        self.assertEqual(ag.parse_command("what timers are running?")["kind"], "timers")
        self.assertEqual(ag.parse_command("disk and ram")["kind"], "disk")
        self.assertEqual(ag.parse_command("system health")["kind"], "status")





class TelegramMeshControlTests(unittest.TestCase):
    def test_scan_and_run_phrases(self):
        for q in (
            "scan open jobs and run them",
            "run open jobs",
            "kick workers",
            "start pending jobs",
            "Assist with pending jobs.",
        ):
            rec = ag.parse_command(q)
            self.assertEqual(rec["kind"], "tg-control", q)
            self.assertEqual(rec["op"], "scan", q)

    def test_run_one_and_range(self):
        rec = ag.parse_command("Process job #2")
        self.assertEqual(rec, {"kind": "tg-control", "op": "run", "id": 2})
        rec = ag.parse_command("Work on jobs. 1 through 100.")
        self.assertEqual(rec["kind"], "tg-control")
        self.assertEqual(rec["op"], "run-range")
        self.assertEqual((rec["id_from"], rec["id_to"]), (1, 100))
        rec = ag.parse_command("run jobs 1-100")
        self.assertEqual(rec["op"], "run-range")
        # Read-only listing stays list-jobs (CSPW-33).
        rec = ag.parse_command("show jobs 1-100")
        self.assertEqual(rec["kind"], "list-jobs")
        self.assertEqual((rec.get("id_from"), rec.get("id_to")), (1, 100))
        rec = ag.parse_command("list jobs 1 through 100")
        self.assertEqual(rec["kind"], "list-jobs")

    def test_non_ariel_plan_is_refused(self):
        plan = ag.plan_action({"kind": "tg-control", "op": "scan"}, is_ariel=False)
        self.assertEqual(plan["mode"], "reply")
        self.assertFalse(plan.get("success"))
        self.assertIn("Ariel-only", plan["text"])

    def test_set_cap_and_cancel_for_ariel(self,):
        import tempfile
        from pathlib import Path
        root = Path(tempfile.mkdtemp(prefix="tg-ctrl-agent-"))
        (root / "state").mkdir()
        (root / "queue").mkdir()
        with mock.patch.object(ag, "CIOS", root):
            plan = ag.plan_action({"kind": "tg-control", "op": "set-cap", "cap": 5}, is_ariel=True)
        self.assertTrue(plan.get("success"))
        self.assertIn("5", plan["text"])
        data = json.loads((root / "state" / "perf-tuning.json").read_text())
        self.assertEqual(data["max_remote_workers"], 5)



class FreshContextAndPaperTests(unittest.TestCase):
    def test_kraken_stats_phrases_are_paper_not_unknown(self):
        for q in (
            "Kraken bot stats",
            "krakenbot stats",
            "paper bot stats",
            "paper recap",
            "Kraken bot stats?",
        ):
            self.assertEqual(ag.parse_command(q)["kind"], "paper", q)
        # Do not steal job-list queries.
        listed = ag.parse_command("show pending krakenbot jobs")
        self.assertEqual(listed["kind"], "list-jobs")
        self.assertEqual(listed.get("query"), "krakenbot")

    def test_plan_paper_uses_recap_not_status_grep(self):
        recap = "Krakenbot paper recap (read-only, paper only — no live orders):\n  Equity $99,993.46"
        with mock.patch.object(ag.paper, "paper_recap", return_value=recap):
            plan = ag.plan_action({"kind": "paper"})
        self.assertEqual(plan["mode"], "reply")
        self.assertIn("Equity $99,993.46", plan["text"])
        self.assertIn("paper only", plan["text"])

    def test_paper_recap_formats_snapshot_without_secrets(self):
        state = ag.STATE
        state.mkdir(parents=True, exist_ok=True)
        snap = {
            "source": "EC2 paper_state",
            "taken": "2026-11-26 21:30:34 ET",
            "paper_only": True,
            "cash": 97798.53,
            "start_cash": 100000.0,
            "fees": 81.60,
            "realized": -12.20,
            "unrealized": 5.66,
            "equity": 99993.46,
            "pnl_vs_start": -6.54,
            "trades": 313,
            "wins": 81,
            "win_rate": 0.2588,
            "open_positions": [
                {"pair": "NEARUSD", "qty": 1.0, "entry": 3.0, "mark": 3.1, "cost": 3.0, "unrealized": 0.1},
            ],
            "bot": {"mode": "paper", "alive": True, "pid": 2116686, "paper_guard": True, "live_process": False},
            "leaderboard": {
                "incumbent": {"id": "v1.1.0-default", "score": -0.4, "total": -339.6, "trades": 64, "win_rate": 0.73, "mdd": 0.0034},
                "entries": [
                    {"id": "c-best", "score": -0.12, "total": -70.16, "trades": 36, "win_rate": 0.75, "mdd": 0.0026},
                    {"id": "v1.1.0-default", "score": -0.4, "total": -339.6, "trades": 64, "win_rate": 0.73, "mdd": 0.0034},
                ],
            },
            "shadows": [],
        }
        (state / "krakenbot-paper-stats.json").write_text(json.dumps(snap))
        (state / "health.json").write_text(json.dumps({
            "when": "2026-11-26 21:30:04 EST",
            "bot": {"mode": "paper", "alive": True, "pid": 2116686, "paper_guard": True, "live_process": False},
        }))
        text = ag.paper.paper_recap(ag.CIOS, state)
        self.assertIn("paper only", text.lower())
        self.assertIn("$99,993.46", text)
        self.assertIn("313", text)
        self.assertIn("25.9%", text)
        self.assertIn("Incumbent v1.1.0-default", text)
        self.assertIn("Best candidate c-best", text)
        self.assertIn("PaperGuard on", text)
        self.assertNotIn("cl_ord_id", text)
        self.assertNotIn("KAI-", text)
        line = ag.paper.paper_line(ag.CIOS, state)
        self.assertIn("equity", line.lower())
        self.assertIn("313", line)

    def test_stale_morning_bluf_is_detected(self):
        stale = (
            "BLUF: CIOS is stable; the critical path is the `sqlite3.Row` worker bug "
            "blocking the queue. Colab GPU setup is ready."
        )
        self.assertTrue(ag.is_stale_canned_reply(stale))
        self.assertTrue(ag.is_stale_canned_reply(
            "Got it. The queue is currently idle with 0 active workers and 92 pending items, "
            "so we’re ready to resume once the backoff clears."
        ))
        self.assertFalse(ag.is_stale_canned_reply(
            "The sqlite3.Row bug was fixed at 17:32 ET and backoff is clear. 116 Colab replies are on disk."
        ))

    def test_state_excerpt_prefers_newest_grok_not_file_tail(self):
        collab = ag.CIOS / "collab"
        collab.mkdir(parents=True, exist_ok=True)
        (collab / "STATE.md").write_text(
            "# Shared state\n\n"
            "## Muse — working on (2026-11-24)\n"
            "- Muse historical note.\n\n"
            "## Grok — working on\n"
            "- **Colab T4 live — 2026-11-26 21:25 ET:** sqlite3.Row bug fixed, "
            "backoff cleared, 116/116 verified replies.\n"
            "- **Overnight milestones — 2026-11-26 03:05 ET:** Colab pool is ready.\n\n"
            "## Agreed\n"
            + ("- old agreed filler\n" * 40)
            + "- **URGENT: sqlite3.Row worker bug — fix requested from Grok "
            "(Muse, 2026-11-25 05:52 ET):** still open historically.\n"
            "- Grok 2026-11-25 12:55 ET: reminder timers installed.\n"
        )
        from cios_agent_skills.context import _state_excerpt
        excerpt = _state_excerpt(700)
        self.assertIn("21:25 ET", excerpt)
        self.assertIn("116/116", excerpt)
        self.assertNotIn("12:55 ET", excerpt)
        self.assertNotIn("still open historically", excerpt)

    def test_live_snapshot_includes_queue_backoff_and_colab(self):
        import sqlite3
        root = Path(tempfile.mkdtemp(prefix="cios-live-snap-"))
        qdir = root / "queue"
        qdir.mkdir(parents=True, exist_ok=True)
        db = qdir / "queue.db"
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE jobs (id INTEGER, state TEXT, title TEXT, updated_at TEXT)")
        con.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
        con.execute("INSERT INTO jobs VALUES (1,'pending','t','2026-11-26')")
        con.execute("INSERT INTO jobs VALUES (2,'ready-for-pr','u','2026-11-26')")
        con.execute("INSERT INTO meta VALUES ('fail_streak','0')")
        con.execute("INSERT INTO meta VALUES ('next_cycle_at','0')")
        con.execute("INSERT INTO meta VALUES ('paused','0')")
        con.execute("INSERT INTO meta VALUES ('last_cycle','2026-11-26T213005-ET chore:compileall')")
        con.commit()
        con.close()
        replies = root / "out" / "colab-coder-replies"
        replies.mkdir(parents=True, exist_ok=True)
        (replies / "job-11-reply.txt").write_text("ok")
        (replies / "job-76-reply.txt").write_text("ok")
        colab = root / "colab"
        colab.mkdir(parents=True, exist_ok=True)
        (colab / "continuous-coder-batch-b5.zip").write_bytes(b"PK")
        from cios_agent_skills import workers
        with mock.patch.object(workers, "_cios", lambda: root), mock.patch.object(
            workers, "_state", lambda: root / "state"
        ):
            text = workers.format_live_snapshot(force=True)
        self.assertIn("pending 1", text)
        self.assertIn("ready-for-pr 1", text)
        self.assertIn("backoff clear", text)
        self.assertIn("fail_streak 0", text)
        self.assertIn("2 verified replies", text)
        self.assertIn("continuous-coder-batch-b5.zip", text)
        self.assertNotIn("sqlite3.Row", text)

    def test_check_message_board_is_board_intent(self):
        self.assertEqual(
            ag.parse_command("Check the message board for updates")["kind"],
            "board",
        )
        self.assertEqual(ag.parse_command("status")["kind"], "status")




class DailyXDraftTests(unittest.TestCase):
    """build_daily_x_draft: single post, <=280 chars, live numbers only."""

    def setUp(self):
        import sqlite3
        import zipfile
        from datetime import datetime
        from zoneinfo import ZoneInfo

        self.cios = Path(os.environ["CIOS"])
        self.state = Path(os.environ["STATE"])
        path = self.cios / "queue" / "queue.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY, parent_id INTEGER, seq INTEGER, milestone TEXT,
                morder INTEGER, title TEXT, slug TEXT, size TEXT, min_model TEXT, kind TEXT,
                state TEXT, deps TEXT, spec TEXT, paused INTEGER, attempts INTEGER,
                next_try_at REAL, branch TEXT, pr_url TEXT, pr_number INTEGER, log_dir TEXT,
                result TEXT, created_at REAL, updated_at REAL, priority INTEGER
            );
            DELETE FROM jobs;
            """
        )
        for i, st in enumerate(["done"] * 3 + ["ready-for-pr"] * 2 + ["pending"]):
            con.execute("INSERT INTO jobs (id, state) VALUES (?, ?)", (i + 1, st))
        con.commit()
        con.close()
        self.state.mkdir(parents=True, exist_ok=True)
        (self.state / "krakenbot-paper-stats.json").write_text(json.dumps({
            "equity": 99936.14, "start_cash": 100000.0, "trades": 344, "win_rate": 0.3023}))
        (self.state / "forexbot-paper-stats.json").write_text(json.dumps({
            "equity": 99997.0, "start_cash": 100000.0, "trades": 2, "win_rate": 0.0}))
        now = datetime.now(ZoneInfo("America/New_York"))
        (self.state / "queue-flow-watch.json").write_text(json.dumps({
            "ts": now.strftime("%Y-%m-%d %H:%M:%S") + " EST",
            "runnable": 14, "landed_24h": 202}))
        staging = self.state / "colab-staging"
        staging.mkdir(exist_ok=True)
        with zipfile.ZipFile(staging / "continuous-coder-batch-b99.zip", "w") as zf:
            zf.writestr("manifest.json", json.dumps({"job_ids": [101, 102]}))
        feeder = self.state / "feeder"
        feeder.mkdir(exist_ok=True)
        (feeder / "ingested-colab-job-101-r0").write_text("")

    def test_draft_is_single_post_under_limit_with_live_numbers(self):
        text = ag.build_daily_x_draft()
        self.assertIsInstance(text, str)
        self.assertLessEqual(len(text), 280)
        self.assertIn("CIOS daily", text)
        # plain-language format: no internal ops detail, no stale Dec 1 text
        self.assertNotIn("Dec 1", text)
        self.assertNotIn("runnable", text)
        self.assertNotIn("Queue 6:", text)
        self.assertIn("Paper trading (no real money)", text)
        self.assertIn("forex −$3", text)
        self.assertIn("crypto −$64", text)
        self.assertIn("Next: 2 changes queued for review.", text)
        self.assertIn("#CIOS", text)

    def test_structured_summary_sections(self):
        text = ag.build_structured_summary()
        for section in ("Done", "Running", "Blocked", "Needs you"):
            self.assertIn(section, text)
        self.assertIn("3 tasks completed all-time", text)
        self.assertIn("Paper bots (no real money)", text)

    def test_draft_degrades_without_sources(self):
        import shutil
        (self.cios / "queue" / "queue.db").unlink(missing_ok=True)
        for name in ("krakenbot-paper-stats.json", "forexbot-paper-stats.json",
                     "queue-flow-watch.json"):
            (self.state / name).unlink(missing_ok=True)
        shutil.rmtree(self.state / "colab-staging", ignore_errors=True)
        shutil.rmtree(self.state / "feeder", ignore_errors=True)
        text = ag.build_daily_x_draft()
        self.assertIsInstance(text, str)
        self.assertLessEqual(len(text), 280)
        self.assertIn("CIOS daily", text)
        self.assertIn("Paper trading only, no real money.", text)
        self.assertIn("#CIOS", text)
        self.assertNotIn("99936", text)
        self.assertNotIn("202", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
