#!/usr/bin/env python3
"""Offline live test of conversational_reply. Does not post to Telegram."""
import os, sys, json
from pathlib import Path
os.environ.pop("CIOS_AGENT_NO_REMOTE", None)
os.environ.setdefault("TZ", "America/New_York")
os.environ.setdefault("HOME", "/root")
os.environ.setdefault("CIOS", "/root/cios")
sys.path.insert(0, "/root/cios/bin")
from cios_agent_skills import remotechat
from cios_agent_skills.evolution import scrub

prompt = "In a friendly, specific way, how does the Ubuntu worker relate to the EC2 t3.micro, and are any GPUs running on Ubuntu itself?"
rec = remotechat.conversational_reply(prompt, cios=Path("/root/cios"), allow_local=True)
# Never dump raw rec if it somehow contained a token; scrub text.
safe = {
    "ok": rec.get("ok"),
    "backend": rec.get("backend"),
    "latency_sec": rec.get("latency_sec"),
    "tried": rec.get("tried"),
    "error": rec.get("error"),
    "text": scrub(rec.get("text") or "")[:500],
    "canned": remotechat.is_canned_unknown(rec.get("text") or ""),
}
print(json.dumps(safe, indent=2))
