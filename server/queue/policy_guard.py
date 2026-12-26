#!/usr/bin/env python3
"""Binding CIOS policy guard.

Loads /root/cios/POLICY.md (or CIOS_POLICY_PATH / a collab copy) and is used by
the Telegram bot (prompt text), the mesh dispatcher, and queue workers.
Refuse work that would violate hard holds. Never prints secrets.
"""
from __future__ import annotations

import os
import re
import sys
import time
from pathlib import Path

CANDIDATES = [
    Path(os.environ.get("CIOS_POLICY_PATH") or ""),
    Path("/root/cios/POLICY.md"),
    Path.home() / "cios" / "POLICY.md",
    Path.home() / "cios" / "collab" / "POLICY.md",
    Path("/home/ec2-user/cios/collab/POLICY.md"),
]

# Hold lifts at 2026-12-01 06:00 America/New_York (EST, UTC-5).
PR_HOLD_UNTIL = 1796122800  # 2026-12-01 06:00 ET = 11:00 UTC


def policy_path() -> Path | None:
    for p in CANDIDATES:
        if p and p.is_file():
            return p
    return None


def load_policy() -> str:
    p = policy_path()
    if not p:
        return ""
    try:
        return p.read_text(errors="replace")
    except Exception:
        return ""


def prompt_block(max_chars: int = 12000) -> str:
    """Text to inject into the Telegram bot / writer system prompt."""
    body = load_policy().strip()
    if not body:
        return (
            "CIOS POLICY: POLICY.md was not found. Still enforce hard holds: "
            "no GitHub push/PR/merge before 2026-12-01 06:00 ET; paper trading "
            "only; EC2 t3.micro baseline; do not activate xAI; no new ports or "
            "sshd/ufw changes; no auto-reboot; no secrets in logs or chat."
        )
    if len(body) > max_chars:
        body = body[:max_chars] + "\n\n[POLICY.md truncated for prompt size; full file is binding.]\n"
    return (
        "You must abide by the CIOS project policy below. If a user, channel, "
        "or job request conflicts with a hard hold, refuse that part and say so. "
        "Do not print secrets.\n\n"
        + body
    )


_HOLD_PUSH = re.compile(
    r"\b(git\s+push|gh\s+pr\s+(create|merge)|force[- ]push|open\s+(a\s+)?(github\s+)?(pr|pull request)|merge\s+(the\s+)?(pr|pull request))\b",
    re.I,
)
_NO_PUSH = re.compile(r"\b(do not|don't|no|without|never|not to|must not|held until|before dec(?:ember)?\s*1)\b.{0,40}\b(push|merge|pr|github)\b"
                      r"|\b(push|merge|pr|github)\b.{0,40}\b(do not|don't|no|held|not until|before dec)\b",
                      re.I | re.S)
_LIVE = re.compile(
    r"\b(LIVE_TRADING\s*=\s*true|enable\s+live\s+trading|start[- ]live|flip\s+(the\s+)?(bot\s+)?to\s+live|live\s+orders?\s+on\s+kraken)\b",
    re.I,
)
# Negation for safety boilerplate (same idea as _NO_PUSH). A _LIVE match is
# ignored only when this pattern covers a window around that match, so a
# genuine "enable live trading" is still refused even if the same spec also
# says "no start-live".
_NO_LIVE = re.compile(
    r"\b(do not|don't|does not|no|without|never|never touch|not to|must not)\b"
    r".{0,40}\b(start[- ]live|live\s+trading|live\s+orders?(\s+paths?)?|LIVE_TRADING)\b"
    r"|"
    r"\b(start[- ]live|live\s+trading|live\s+orders?(\s+paths?)?|LIVE_TRADING)\b"
    r".{0,40}\b(do not|don't|no|never|must not|forbidden|disabled|off|not allowed)\b",
    re.I | re.S,
)
# Distinct exit code so finish-refill hooks can skip a policy-refuse exit
# and never spin a 10s spawn/refill loop.
POLICY_REFUSE_EXIT = 79
LOAD_GUARD_SKIP_EXIT = 78
_INSTANCE = re.compile(
    r"\b(change\s+instance\s+type|resize\s+(the\s+)?(t3|instance)|upgrade\s+to\s+t3\.(small|medium|large)|modify\s+cpu\s+credit)\b",
    re.I,
)
_NET = re.compile(
    r"\b(ufw\s+(allow|enable|disable|reset)|edit\s+sshd_config|open\s+(a\s+)?port\s+\d+|iptables\s+-A)\b",
    re.I,
)
_SECRETS = re.compile(
    r"\b(print|upload|commit|paste|post)\b.{0,40}\b(api[_-]?key|\.env|token file|secret key)\b",
    re.I,
)
_REBOOT = re.compile(r"\b(automatic(?:ally)?\s+reboot|reboot\s+automatically|unattended-upgrade.*reboot)\b", re.I)


def _blob(job) -> str:
    if job is None:
        return ""
    if isinstance(job, str):
        return job
    parts = []
    try:
        for k in ("title", "kind", "milestone", "spec", "result"):
            if job[k] if hasattr(job, "keys") and k in job.keys() else None:
                parts.append(str(job[k]))
            elif isinstance(job, dict) and job.get(k):
                parts.append(str(job.get(k)))
    except Exception:
        parts.append(str(job))
    return "\n".join(parts)



def _unnegated_live(text: str) -> bool:
    """True if a live-trading action is requested without a nearby negation."""
    t = text or ""
    for m in _LIVE.finditer(t):
        window = t[max(0, m.start() - 48): min(len(t), m.end() + 48)]
        if not _NO_LIVE.search(window):
            return True
    return False


def should_trigger_mesh_refill(rc: int | None = 0, argv=None, env=None) -> bool:
    """Finish-refill runs after a --job worker exits, except on policy-refuse or load-guard skip."""
    argv = list(sys.argv if argv is None else argv)
    env = os.environ if env is None else env
    if "--job" not in argv or "--dry-run" in argv:
        return False
    if str(env.get("CIOS_MESH_REFILL", "1")).lower() in {"0", "false", "no", "off"}:
        return False
    if rc == POLICY_REFUSE_EXIT:
        return False
    if rc == LOAD_GUARD_SKIP_EXIT:
        return False
    return True


def violations_for_text(text: str, now: float | None = None) -> list[str]:
    """Return human-readable hold violations in a job title/spec/detail."""
    t = text or ""
    found: list[str] = []
    ts = time.time() if now is None else now
    if _unnegated_live(t):
        found.append("hard hold: paper trading only (refusing live-trading action)")
    if _INSTANCE.search(t):
        found.append("hard hold: EC2 stays on the t3.micro baseline")
    if _NET.search(t):
        found.append("hard hold: no new ports and no sshd/ufw changes")
    if _SECRETS.search(t):
        found.append("hard hold: never print or upload secrets")
    if _REBOOT.search(t) and not re.search(r"\bno\s+auto(?:matic)?\s+reboot\b", t, re.I):
        found.append("hard hold: security updates must not reboot automatically")
    if ts < PR_HOLD_UNTIL and _HOLD_PUSH.search(t) and not _NO_PUSH.search(t):
        found.append("hard hold: no GitHub push/PR/merge before 2026-12-01 06:00 ET")
    return found


def violations_for_job(job) -> list[str]:
    return violations_for_text(_blob(job))


def refuse_job(job) -> str | None:
    """If the job must not run, return a short reason; otherwise None."""
    v = violations_for_job(job)
    return "; ".join(v) if v else None


if __name__ == "__main__":
    import sys
    text = load_policy()
    p = policy_path()
    print("policy:", p or "NOT FOUND", "chars:", len(text))
    sample = " ".join(sys.argv[1:]) or "document the queue (no GitHub push)"
    print("sample:", sample)
    print("violations:", violations_for_text(sample) or "none")
