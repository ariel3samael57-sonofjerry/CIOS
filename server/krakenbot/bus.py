"""Kraken research <-> decision message bus (PAPER ONLY, local, versioned).

SQLite at ~/cios/state/kraken-bus/bus.db (override KRAKEN_BUS_DIR).
Producers publish schema-validated JSON messages on a topic; each consumer
keeps its own cursor and reads only topics meant for it.

Rules enforced here (not left to callers):
  * schema version + required fields + types per topic; unknown topics refused
  * payload size cap (MAX_PAYLOAD bytes), string length cap, depth cap
  * anything that looks like a key, secret, token, wallet or account data is
    refused (key names and value patterns)
  * bounded storage: oldest rows pruned beyond MAX_ROWS or MAX_AGE_S
The bus carries numbers and short text only. Nothing read from it can place
an order: consumers turn messages into research inputs or advisory hints.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import time
from pathlib import Path

SCHEMA_VERSION = 1
MAX_PAYLOAD = 16384
MAX_STR = 400
MAX_DEPTH = 5
MAX_LIST = 200
MAX_ROWS = 5000
MAX_AGE_S = 21 * 86400

# topic -> (producer, consumer, required fields {name: type})
NUM = (int, float)
TOPICS = {
    "research.findings": ("research", "decision", {
        "signal_stats": dict,      # {signal: {"n": int, "precision": float, "fp_rate": float}}
        "regime_stats": dict,      # {regime: {"n": int, "win_rate": float, "pnl": float}}
        "candidates": list,        # [{"id": str, "score": float, "params"?: dict}]
        "confidence": NUM,         # 0..1
    }),
    "research.webintel": ("research", "decision", {
        "coins": dict,             # {pair: {"score": float, "events": [str], "n": int}}
        "market": dict,            # {"fear_greed": int|None, ...}
        "sources": dict,           # {source: {"ok": bool, "items": int, "ts": float}}
        "validated": bool,         # False until replay/shadow validation gives weight
    }),
    "research.macro": ("research", "decision", {
        "assets": dict,            # {symbol: {"corr30": float, "best_lag": int, "lag_corr": float, "n": int, "confidence": float}}
        "regime": dict,            # {"risk": "on"|"off"|"neutral", "dollar": "strong"|"weak"|"neutral", ...}
        "flows": dict,             # {"stablecoin_supply_chg_7d_pct": float|None, "etf_headlines": int}
        "validated": bool,
    }),
    "decision.feedback": ("decision", "research", {
        "window_s": NUM,
        "signal_outcomes": dict,   # {signal: {"n": int, "wins": int, "pnl": float}}
        "regime_outcomes": dict,   # {regime: {"n": int, "wins": int, "pnl": float}}
        "totals": dict,            # {"trades": int, "wins": int, "pnl": float, "fees": float}
    }),
    "decision.request": ("decision", "research", {
        "area": str,               # e.g. "signal:momentum", "regime:Extreme Fear"
        "reason": str,
        "priority": NUM,           # 0..1
    }),
}

FORBIDDEN_KEYS = re.compile(
    r"(api[_-]?key|secret|token|password|passwd|private|wallet|seed|mnemonic|nonce|otp|"
    r"account|balance|address|credential|auth|cookie|session|iban|card)", re.I)
FORBIDDEN_VALUES = re.compile(
    r"(-----BEGIN|\bxprv|\bsk-[A-Za-z0-9]{16,}|\bghp_[A-Za-z0-9]{20,}|\bAIza[0-9A-Za-z_\-]{20,}|"
    r"\b[A-Za-z0-9+/]{64,}={0,2}|\b0x[a-fA-F0-9]{40}\b|\b(bc1|[13])[a-zA-HJ-NP-Z0-9]{25,62}\b|"
    r"KRAKEN_API|LIVE_TRADING\s*=|EXECUTE_ORDERS\s*=)")
# Keys that are allowed even though they contain a forbidden word.
ALLOWED_KEYS = {"cash_tied_up_pct"}


class BusError(ValueError):
    pass


def bus_dir() -> Path:
    return Path(os.environ.get("KRAKEN_BUS_DIR", Path.home() / "cios" / "state" / "kraken-bus"))


def _connect(root=None):
    root = Path(root) if root else bus_dir()
    root.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(root / "bus.db"), timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, topic TEXT, producer TEXT,"
              " schema INTEGER, ts REAL, payload TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS cursors(consumer TEXT, topic TEXT, last_id INTEGER,"
              " PRIMARY KEY(consumer, topic))")
    c.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
    c.execute("INSERT OR IGNORE INTO meta(k,v) VALUES('schema_version',?)", (str(SCHEMA_VERSION),))
    return c


def _check_value(v, path, depth):
    if depth > MAX_DEPTH:
        raise BusError(f"too deep at {path}")
    if isinstance(v, bool) or v is None:
        return
    if isinstance(v, NUM):
        if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))):
            raise BusError(f"non-finite number at {path}")
        return
    if isinstance(v, str):
        if len(v) > MAX_STR:
            raise BusError(f"string too long at {path}")
        if FORBIDDEN_VALUES.search(v):
            raise BusError(f"secret-like value at {path}")
        return
    if isinstance(v, list):
        if len(v) > MAX_LIST:
            raise BusError(f"list too long at {path}")
        for i, x in enumerate(v):
            _check_value(x, f"{path}[{i}]", depth + 1)
        return
    if isinstance(v, dict):
        if len(v) > MAX_LIST:
            raise BusError(f"dict too large at {path}")
        for k, x in v.items():
            if not isinstance(k, str) or len(k) > 80:
                raise BusError(f"bad key at {path}")
            if FORBIDDEN_KEYS.search(k) and k not in ALLOWED_KEYS:
                raise BusError(f"forbidden key {k!r} at {path}")
            if FORBIDDEN_VALUES.search(k):
                raise BusError(f"secret-like key at {path}")
            _check_value(x, f"{path}.{k}", depth + 1)
        return
    raise BusError(f"unsupported type {type(v).__name__} at {path}")


def validate(topic, producer, payload):
    if topic not in TOPICS:
        raise BusError(f"unknown topic {topic!r}")
    want_producer, _, required = TOPICS[topic]
    if producer != want_producer:
        raise BusError(f"{producer!r} may not publish {topic!r}")
    if not isinstance(payload, dict):
        raise BusError("payload must be an object")
    for name, typ in required.items():
        if name not in payload:
            raise BusError(f"missing field {name!r}")
        if not isinstance(payload[name], typ) or (typ is NUM and isinstance(payload[name], bool)):
            raise BusError(f"field {name!r} has wrong type")
    _check_value(payload, "$", 0)
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    if len(text.encode()) > MAX_PAYLOAD:
        raise BusError(f"payload over {MAX_PAYLOAD} bytes")
    return text


def publish(topic, producer, payload, root=None, now=None):
    text = validate(topic, producer, payload)
    now = time.time() if now is None else now
    c = _connect(root)
    try:
        cur = c.execute("INSERT INTO messages(topic,producer,schema,ts,payload) VALUES(?,?,?,?,?)",
                        (topic, producer, SCHEMA_VERSION, now, text))
        mid = cur.lastrowid
        c.execute("DELETE FROM messages WHERE ts < ?", (now - MAX_AGE_S,))
        c.execute("DELETE FROM messages WHERE id <= (SELECT MAX(id) FROM messages) - ?", (MAX_ROWS,))
        c.commit()
        return mid
    finally:
        c.close()


def consume(consumer, topics=None, root=None, limit=50, advance=True):
    """Messages addressed to *consumer* after its cursor. Re-validated on read."""
    wanted = [t for t, (_, cons, _) in TOPICS.items() if cons == consumer and (topics is None or t in topics)]
    out = []
    c = _connect(root)
    try:
        for t in wanted:
            row = c.execute("SELECT last_id FROM cursors WHERE consumer=? AND topic=?", (consumer, t)).fetchone()
            last = row["last_id"] if row else 0
            rows = c.execute("SELECT * FROM messages WHERE topic=? AND id>? ORDER BY id LIMIT ?",
                             (t, last, limit)).fetchall()
            for r in rows:
                last = r["id"]
                try:
                    if r["schema"] != SCHEMA_VERSION:
                        continue
                    payload = json.loads(r["payload"])
                    validate(t, r["producer"], payload)
                except Exception:
                    continue
                out.append({"id": r["id"], "topic": t, "ts": r["ts"], "payload": payload})
            if advance and rows:
                c.execute("INSERT INTO cursors(consumer,topic,last_id) VALUES(?,?,?) "
                          "ON CONFLICT(consumer,topic) DO UPDATE SET last_id=excluded.last_id", (consumer, t, last))
        c.commit()
    finally:
        c.close()
    return out


def latest(topic, root=None):
    c = _connect(root)
    try:
        r = c.execute("SELECT * FROM messages WHERE topic=? ORDER BY id DESC LIMIT 1", (topic,)).fetchone()
        return {"id": r["id"], "ts": r["ts"], "payload": json.loads(r["payload"])} if r else None
    finally:
        c.close()


def stats(root=None):
    c = _connect(root)
    try:
        return {r["topic"]: r["n"] for r in c.execute("SELECT topic, COUNT(*) n FROM messages GROUP BY topic")}
    finally:
        c.close()
