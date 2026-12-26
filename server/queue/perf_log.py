#!/usr/bin/env python3
"""CIOS performance metrics (Ubuntu only). JSONL + SQLite under /root/cios/state/.

Never prints secrets. Used by the isolated job worker, the Telegram writer hook,
and the daily evaluator. No hard-hold changes.
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
from pathlib import Path

CIOS = Path(os.environ.get("CIOS", "/root/cios"))
STATE = Path(os.environ.get("STATE", str(CIOS / "state")))
JSONL = STATE / "perf-metrics.jsonl"
SQLITE = STATE / "perf-metrics.sqlite"
ET = "America/New_York"

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY,
  ts REAL NOT NULL,
  ts_et TEXT NOT NULL,
  kind TEXT NOT NULL,
  job_id INTEGER,
  backend TEXT,
  model TEXT,
  duration_sec REAL,
  tokens INTEGER,
  passed INTEGER,
  fail_class TEXT,
  fail_reason TEXT,
  retries INTEGER,
  quality TEXT,
  extra TEXT
);
CREATE INDEX IF NOT EXISTS ev_kind_ts ON events(kind, ts);
CREATE INDEX IF NOT EXISTS ev_backend_ts ON events(backend, ts);
"""


def _ts_et(ts: float | None = None) -> str:
    os.environ.setdefault("TZ", ET)
    time.tzset()
    return time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(ts or time.time()))


def _db() -> sqlite3.Connection:
    STATE.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(SQLITE), timeout=15)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA busy_timeout=5000")
    c.executescript(SCHEMA)
    return c


def record(kind: str, **kw) -> None:
    """Append one metric event to JSONL and SQLite. Best-effort, never raises to callers."""
    try:
        now = time.time()
        ev = {
            "ts": now,
            "ts_et": _ts_et(now),
            "kind": kind,
            "job_id": kw.get("job_id"),
            "backend": kw.get("backend") or "",
            "model": kw.get("model") or "",
            "duration_sec": kw.get("duration_sec"),
            "tokens": kw.get("tokens"),
            "passed": kw.get("passed"),
            "fail_class": (kw.get("fail_class") or "")[:80],
            "fail_reason": (kw.get("fail_reason") or "")[:400],
            "retries": kw.get("retries"),
            "quality": (kw.get("quality") or "")[:200],
            "extra": kw.get("extra") if isinstance(kw.get("extra"), str) else json.dumps(kw.get("extra") or {}, default=str),
        }
        STATE.mkdir(parents=True, exist_ok=True)
        with JSONL.open("a") as f:
            f.write(json.dumps(ev, default=str) + "\n")
        c = _db()
        c.execute(
            "INSERT INTO events(ts,ts_et,kind,job_id,backend,model,duration_sec,tokens,passed,"
            "fail_class,fail_reason,retries,quality,extra) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (ev["ts"], ev["ts_et"], ev["kind"], ev["job_id"], ev["backend"], ev["model"],
             ev["duration_sec"], ev["tokens"], 1 if ev["passed"] else (0 if ev["passed"] is not None else None),
             ev["fail_class"], ev["fail_reason"], ev["retries"], ev["quality"], ev["extra"]),
        )
        c.commit()
        c.close()
    except Exception:
        pass


def classify_result(result: str, state: str) -> tuple[str, str]:
    t = (result or "") + " " + (state or "")
    low = t.lower()
    if state in ("done", "ready-for-pr", "review"):
        return "", ""
    for cls, keys in (
        ("junk-patch", ("junk-patch", "no '## '", "code fences", "unusable model output", "no safe changed paths")),
        ("patch-format", ("patch-format", "did not apply", "no valid patches", "no unified diff")),
        ("git-race", ("shallow file has changed", "index.lock", "unable to create file", "cannot lock ref")),
        ("host-gate", ("host gate", "test-failure", "unit tests failed")),
        ("timeout", ("timeout", "timed out")),
        ("policy-refuse", ("policy-refuse", "hard hold")),
        ("disk", ("disk guard",)),
    ):
        if any(k in low for k in keys):
            return cls, (result or state or cls)[:400]
    if state in ("failed", "pending") and result:
        return "other", result[:400]
    return "", (result or "")[:400]


def recent_baseline(hours: float = 24) -> dict:
    """Aggregate a short baseline from the metrics store."""
    out = {"jobs": 0, "passed": 0, "failed": 0, "by_backend": {}, "by_class": {}, "writer": {"n": 0, "ok": 0, "avg_sec": None}, "hours": hours}
    try:
        c = _db()
        cut = time.time() - hours * 3600
        for row in c.execute(
            "SELECT kind,backend,passed,fail_class,duration_sec FROM events WHERE ts>=?",
            (cut,),
        ):
            kind, backend, passed, fail_class, dur = row
            if kind == "job":
                out["jobs"] += 1
                if passed:
                    out["passed"] += 1
                else:
                    out["failed"] += 1
                b = backend or "unknown"
                rec = out["by_backend"].setdefault(b, {"n": 0, "pass": 0, "dur": []})
                rec["n"] += 1
                rec["pass"] += 1 if passed else 0
                if dur is not None:
                    rec["dur"].append(float(dur))
                if fail_class:
                    out["by_class"][fail_class] = out["by_class"].get(fail_class, 0) + 1
            elif kind == "writer":
                out["writer"]["n"] += 1
                out["writer"]["ok"] += 1 if passed else 0
                if dur is not None:
                    out["writer"].setdefault("dur", []).append(float(dur))
        c.close()
        for rec in out["by_backend"].values():
            durs = rec.pop("dur", [])
            rec["avg_sec"] = round(sum(durs) / len(durs), 1) if durs else None
            rec["pass_rate"] = round(rec["pass"] / rec["n"], 3) if rec["n"] else None
        wd = out["writer"].pop("dur", [])
        out["writer"]["avg_sec"] = round(sum(wd) / len(wd), 1) if wd else None
    except Exception as e:
        out["error"] = type(e).__name__
    return out


if __name__ == "__main__":
    print(json.dumps(recent_baseline(), indent=2))
