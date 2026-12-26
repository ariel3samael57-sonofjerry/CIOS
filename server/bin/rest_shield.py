#!/usr/bin/env python3
"""Rest-hours approval shield (Adam 2026-12-03).

During the rest window (default 01:00-08:00 America/New_York), non-urgent
approval requests and prompts from Muse + CIOS systems are HELD in a queue
instead of prompting Adam on Telegram. Held items are never auto-approved or
acted on. At digest time (08:00 ET) one organized digest lists every held
decision. Only urgent security alerts break through immediately:

  - intrusion / ban alerts (security monitor, fail2ban)
  - safety-guard breach attempts (PaperGuard, kill switch, guard tamper)
  - server-down alerts (host/service unreachable)

Hard denylist items (keys, wallets, PaperGuard changes, live trading) are
never approved by anyone; the shield does not change that. Adam can lift or
change the shield anytime: edit /root/cios/state/rest-shield.json or run
`rest_shield.py off|on|status|queue`.

Used by tg-notify (hold non-breakthrough sends) and tg-approval (hold
approval posts). Digest sender: cios-rest-digest.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

CIOS = Path(os.environ.get("CIOS") or "/root/cios")
STATE = CIOS / "state"
CONFIG_PATH = STATE / "rest-shield.json"
QUEUE_PATH = STATE / "rest-shield-queue.json"
LOG_PATH = CIOS / "out" / "admin" / "rest-shield.log"

DEFAULT_CONFIG = {
    "enabled": True,
    "timezone": "America/New_York",
    "window_start": "01:00",
    "window_end": "08:00",
    "digest_time": "08:00",
    "destination": "telegram",
    "breakthrough": {
        "intrusion_ban": [
            r"fail2ban", r"\bbanned\b", r"brute.?force", r"intrusion",
            r"unauthorized (login|access|ssh)", r"ssh attack", r"port scan",
            r"repeat.?offender", r"credential stuffing",
        ],
        "guard_breach": [
            r"paperguard", r"guard (breach|violat|tamper|bypass)",
            r"kill.?switch", r"safety guard", r"live.?trading (attempt|breach)",
            r"paper.?only (breach|violat)",
        ],
        "server_down": [
            r"server down", r"host down", r"unreachable", r"host unreachable",
            r"service down", r"sshd down", r"disk full", r"out of disk",
        ],
        "explicit_security": [
            r"\[security\]", r"security (alert|incident|breach)",
            r"satan.*(high|critical)", r"(high|critical).*satan",
        ],
    },
    "hold_kinds": ["info", "report", "daily", "alert", "test"],
}


def _log(msg: str) -> None:
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S %Z") + " rest-shield: " + str(msg) + "\n")
    except Exception:
        pass


def load_config() -> dict:
    try:
        cfg = json.loads(CONFIG_PATH.read_text())
        merged = dict(DEFAULT_CONFIG)
        merged.update(cfg)
        return merged
    except Exception:
        return dict(DEFAULT_CONFIG)


def save_config(cfg: dict) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2) + "\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, CONFIG_PATH)


def now_local(cfg: dict) -> datetime:
    return datetime.now(ZoneInfo(cfg.get("timezone") or "America/New_York"))


def _mins(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def in_window(cfg: dict | None = None, at: datetime | None = None) -> bool:
    cfg = cfg or load_config()
    if not cfg.get("enabled", True):
        return False
    at = at or now_local(cfg)
    cur = at.hour * 60 + at.minute
    start = _mins(cfg.get("window_start", "01:00"))
    end = _mins(cfg.get("window_end", "08:00"))
    if start <= end:
        return start <= cur < end
    return cur >= start or cur < end  # window wraps midnight


def breakthrough_category(text: str, kind: str = "", cfg: dict | None = None) -> str | None:
    """Return breakthrough category name if this alert is urgent security."""
    cfg = cfg or load_config()
    t = (text or "").lower()
    for cat, patterns in (cfg.get("breakthrough") or {}).items():
        for pat in patterns:
            if re.search(pat, t):
                return cat
    return None


def should_hold(text: str, kind: str = "info", cfg: dict | None = None) -> tuple[bool, str | None]:
    """(hold?, breakthrough_category). Digest sends never hold."""
    cfg = cfg or load_config()
    if kind == "digest":
        return False, None
    cat = breakthrough_category(text, kind, cfg)
    if cat:
        return False, cat
    if in_window(cfg):
        return True, None
    return False, None


def _load_queue() -> dict:
    try:
        return json.loads(QUEUE_PATH.read_text())
    except Exception:
        return {"items": [], "history": []}


def _save_queue(q: dict) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    tmp = QUEUE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(q, indent=2) + "\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, QUEUE_PATH)


def hold_item(source: str, kind: str, text: str, context: str = "", ref: str = "") -> dict:
    q = _load_queue()
    item = {
        "id": "held-%d-%s" % (int(time.time()), os.urandom(2).hex()),
        "ts": now_local(load_config()).isoformat(),
        "source": source,
        "kind": kind,
        "text": (text or "")[:1500],
        "context": (context or "")[:800],
        "ref": ref,
        "status": "held",
        "digest_count": 0,
    }
    q.setdefault("items", []).append(item)
    _save_queue(q)
    _log("held %s kind=%s ref=%s" % (item["id"], kind, ref))
    return item


def held_items() -> list[dict]:
    return [i for i in _load_queue().get("items", []) if i.get("status") == "held"]


def mark_digested(ids: list[str]) -> None:
    q = _load_queue()
    for i in q.get("items", []):
        if i.get("id") in ids and i.get("status") == "held":
            i["status"] = "digested"
            i["digest_count"] = int(i.get("digest_count") or 0) + 1
    q["history"] = (q.get("history") or [])[-199:] + [
        {"ts": now_local(load_config()).isoformat(), "digested": ids}
    ]
    _save_queue(q)


def main() -> int:
    p = argparse.ArgumentParser(description="Rest-hours approval shield control.")
    p.add_argument("cmd", choices=["status", "on", "off", "queue", "check"])
    p.add_argument("--text", default="")
    p.add_argument("--kind", default="info")
    a = p.parse_args()
    cfg = load_config()
    if a.cmd == "status":
        print(json.dumps({
            "enabled": cfg.get("enabled"), "in_window_now": in_window(cfg),
            "window": "%s-%s %s" % (cfg.get("window_start"), cfg.get("window_end"), cfg.get("timezone")),
            "digest_time": cfg.get("digest_time"), "destination": cfg.get("destination"),
            "held_count": len(held_items()),
        }, indent=2))
    elif a.cmd == "on":
        cfg["enabled"] = True
        save_config(cfg)
        _log("shield ON")
        print("rest shield on")
    elif a.cmd == "off":
        cfg["enabled"] = False
        save_config(cfg)
        _log("shield OFF (lifted)")
        print("rest shield off")
    elif a.cmd == "queue":
        print(json.dumps(held_items(), indent=2))
    elif a.cmd == "check":
        hold, cat = should_hold(a.text, a.kind, cfg)
        print(json.dumps({"hold": hold, "breakthrough": cat, "in_window": in_window(cfg)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
