#!/usr/bin/env python3
"""Report backend AI engine quota/reset times to Adam's Telegram channel.

Reads the model usage state (~/cios/state/model-usage.json) and daily caps
(~/cios/queue/config.ini), computes each backend's next daily reset using
cios-model's own next_daily_reset_ts (with a local fallback), and posts a
one-line-per-backend summary via tg-notify.

Run daily (cron 08:00 ET). Safe to run manually; the dedupe key includes
the hour so a manual run and the cron run never suppress each other.
"""
import configparser
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HOME = os.path.expanduser("~")
USAGE_PATH = os.path.join(HOME, "cios/state/model-usage.json")
CFG_PATH = os.path.join(HOME, "cios/queue/config.ini")
CM_PATH = os.path.join(HOME, "cios/bin/cios-model")
TG = os.path.join(HOME, "cios/bin/tg-notify")
ET = ZoneInfo("America/New_York")


def load_cm():
    """Import cios-model (safe: it has a __main__ guard; import is ~0.05s)."""
    try:
        loader = importlib.machinery.SourceFileLoader("cm", CM_PATH)
        spec = importlib.util.spec_from_loader("cm", loader)
        m = importlib.util.module_from_spec(spec)
        loader.exec_module(m)
        return m
    except Exception:
        return None


def fallback_reset_ts(backend):
    """Replicate cios-model.next_daily_reset_ts (Gemini midnight Pacific,
    electronhub 21:00 UTC, everything else midnight UTC)."""
    now = datetime.now(timezone.utc)
    if backend == "gemini":
        pac = now.astimezone(ZoneInfo("America/Los_Angeles"))
        nxt = (pac + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return nxt.timestamp()
    if backend == "electronhub":
        if now.hour >= 21:
            nxt = (now + timedelta(days=1)).replace(hour=21, minute=0, second=0, microsecond=0)
        else:
            nxt = now.replace(hour=21, minute=0, second=0, microsecond=0)
        return nxt.timestamp()
    nxt = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return nxt.timestamp()


def fmt_et(ts):
    """Format a unix timestamp as 'Tue 7:00 PM' in ET."""
    return datetime.fromtimestamp(ts, ET).strftime("%a %I:%M %p").replace(" 0", " ")


def main():
    # Config: backend chain + daily caps
    chain, caps = [], {}
    try:
        c = configparser.ConfigParser()
        c.read(CFG_PATH)
        for sec in c.sections():
            if c.has_option(sec, "backend_chain"):
                chain = [b.strip() for b in c.get(sec, "backend_chain").split(",") if b.strip()]
                for b in chain:
                    try:
                        caps[b] = int(c.get(sec, f"{b}_daily_cap"))
                    except Exception:
                        pass
                break
    except Exception as e:
        print(f"config read failed: {e}")
    if not chain:
        chain = ["gemini", "groq", "cloudflare", "electronhub", "openrouter", "pollinations", "speka", "local"]

    # Usage state
    try:
        usage = json.load(open(USAGE_PATH))
    except Exception as e:
        print(f"usage read failed: {e}")
        usage = {}

    cm = load_cm()
    now = time.time()
    lines = []
    for b in chain:
        if b == "local":
            lines.append("local: always on (no quota)")
            continue
        rec = usage.get(b) if isinstance(usage.get(b), dict) else {}
        count = rec.get("count", 0)
        cap = caps.get(b, 0)
        count_s = f"{count}/{cap}" if cap else f"{count}"
        # Status
        status = "OK"
        budget = usage.get(f"{b}_budget") if isinstance(usage.get(f"{b}_budget"), dict) else {}
        if budget.get("exhausted"):
            reason = budget.get("reason", "")
            status = f"EXHAUSTED ({reason})" if reason else "EXHAUSTED"
        elif rec.get("benched"):
            until = rec.get("backoff_until", 0)
            status = f"BENCHED until {fmt_et(until)}" if until else "BENCHED"
        elif rec.get("backoff_until", 0) and rec["backoff_until"] > now:
            reason = rec.get("backoff_reason", "")
            status = f"BACKOFF until {fmt_et(rec['backoff_until'])}"
            if reason:
                status += f" ({reason})"
        # Next reset
        reset_ts = None
        if cm is not None and hasattr(cm, "next_daily_reset_ts"):
            try:
                reset_ts = cm.next_daily_reset_ts(b)
            except Exception:
                reset_ts = None
        if reset_ts is None:
            reset_ts = fallback_reset_ts(b)
        lines.append(f"{b}: {count_s}, {status}, resets {fmt_et(reset_ts)}")

    header = "Backend AI reset times — " + datetime.now(ET).strftime("%a %b %d, %I:%M %p ET").replace(" 0", " ")
    text = header + "\n\n" + "\n".join(lines)
    dedupe = "backend-reset-" + datetime.now(ET).strftime("%Y-%m-%d-%H")
    r = subprocess.run([TG, "--kind", "report", "--dedupe", dedupe, text],
                       check=False, capture_output=True, text=True)
    print(text)
    print(f"tg-notify rc={r.returncode}")
    return 0 if r.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
