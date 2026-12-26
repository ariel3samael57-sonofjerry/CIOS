"""Alternative.me Fear & Greed index. Public HTTP only, no keys.

Live value is cached for 4 hours. Any fetch or parse failure returns a
neutral 50 so a dead feed cannot move scoring. Optional daily history
lives under ~/cios/data for backtests (look-ahead-safe by date).
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

URL = "https://api.alternative.me/fng/"
TTL = 4 * 3600
NEUTRAL = {"value": 50, "classification": "Neutral", "source": "fallback"}
CACHE_PATH = Path(os.environ.get("CIOS_FNG_PATH", "data/fear_greed.json"))
HISTORY_PATH = Path(os.environ.get("CIOS_FNG_HISTORY", "/home/ec2-user/cios/data/fng_history.json"))


def _cache_path() -> Path:
    return Path(os.environ.get("CIOS_FNG_PATH", "data/fear_greed.json"))


def _disabled() -> bool:
    return os.environ.get("CIOS_FNG_DISABLE", "").lower() in {"1", "true", "yes"}


def _neutral(reason="fallback"):
    return {"value": 50, "classification": "Neutral", "source": reason, "ts": time.time()}


def _parse(payload, source):
    data = (payload or {}).get("data") or []
    if not data:
        return None
    row = data[0]
    value = int(row["value"])
    if value < 0 or value > 100:
        return None
    return {
        "value": value,
        "classification": str(row.get("value_classification") or "Unknown"),
        "source": source,
        "ts": time.time(),
        "as_of": int(row.get("timestamp") or 0),
    }


def _read_cache(path, ttl, now):
    if not path.exists():
        return None
    try:
        rec = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    if rec.get("value") is None:
        return None
    if ttl is not None and (now - float(rec.get("ts") or 0)) > ttl:
        return None
    return rec


def _write_cache(path, rec):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, indent=1, sort_keys=True))
        os.replace(tmp, path)
    except OSError:
        pass


def _fetch(url, timeout=8):
    import requests
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json()


def get(now=None, cache_path=None, fetch=_fetch):
    """Current index, cached 4h. Never raises; missing data is Neutral/50."""
    if _disabled():
        return _neutral("disabled")
    now = time.time() if now is None else now
    path = Path(cache_path) if cache_path else _cache_path()
    hit = _read_cache(path, TTL, now)
    if hit:
        hit = dict(hit)
        hit["source"] = hit.get("source") or "cache"
        return hit
    try:
        rec = _parse(_fetch(URL + "?limit=1"), "alternative.me")
        if rec:
            _write_cache(path, rec)
            return rec
    except Exception:
        pass
    stale = _read_cache(path, ttl=None, now=now)
    if stale:
        stale = dict(stale)
        stale["source"] = "stale"
        return stale
    return _neutral("fallback")


def refresh_history(fetch=_fetch, path=None, limit=365):
    """Download daily history for backtests. Returns {yyyymmdd or unixday: value}."""
    path = Path(path) if path else HISTORY_PATH
    try:
        payload = fetch("%s?limit=%d" % (URL, int(limit)))
        rows = (payload or {}).get("data") or []
        hist = {}
        for row in rows:
            try:
                value = int(row["value"])
                ts = int(row["timestamp"])
            except (KeyError, TypeError, ValueError):
                continue
            hist[str(ts // 86400)] = value
        if hist:
            rec = {"updated": time.time(), "values": hist}
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(rec))
            os.replace(tmp, path)
            return hist
    except Exception:
        pass
    return load_history(path)


def load_history(path=None):
    path = Path(path) if path else HISTORY_PATH
    try:
        rec = json.loads(path.read_text())
        return {str(k): int(v) for k, v in (rec.get("values") or {}).items()}
    except (OSError, ValueError, TypeError):
        return {}


def value_on(ts, history=None):
    """Fear & Greed at the UTC day of `ts`. Neutral 50 if unknown (no look-ahead fill)."""
    hist = history if history is not None else load_history()
    if not hist:
        return 50
    key = str(int(ts) // 86400)
    if key in hist:
        return hist[key]
    return 50
