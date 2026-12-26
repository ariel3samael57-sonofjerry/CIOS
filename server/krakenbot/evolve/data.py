"""Historical OHLC cache from Kraken's PUBLIC endpoints (no keys).

Small CSVs under ~/cios/data/ohlc (one per pair and interval), merged on
every run so history accumulates beyond Kraken's 720-bar window. Rows are
capped per file and the total cache is capped well under 500 MB.
"""

from __future__ import annotations

import csv
import json
import os
import statistics
import time
from pathlib import Path

from .effects import require

DATA_ROOT = Path(os.environ.get("CIOS_EVOLVE_DATA", "/home/ec2-user/cios/data"))
BASE_URL = "https://api.kraken.com/0/public/"
MAX_ROWS = {5: 8640, 15: 2880}          # 30 days each (cache); evolve loads a shorter window
CACHE_CAP_BYTES = 450 * 1024 * 1024     # hard ceiling (< 500 MB)
MIN_SLIP, MAX_SLIP = 0.0005, 0.02       # per side
LOOKBACK_DAYS = 14                      # same cap as self-dev's 14-day replay window
WARMUP_BARS = {5: 80, 15: 80}           # extra bars before the window for indicators


class PublicClient:
    """Read-only public client. Has no private() method at all."""

    def __init__(self, session=None, min_interval=1.1):
        import requests

        self.s = session or requests.Session()
        self.min_interval = min_interval
        self._last = 0.0

    def public(self, method, params=None):
        require("net.public")
        wait = self.min_interval - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.time()
        r = self.s.get(BASE_URL + method, params=params or {}, timeout=20)
        j = r.json()
        if j.get("error"):
            raise RuntimeError("; ".join(j["error"]))
        return j["result"]


def universe(client, limit=None) -> list:
    """Same selection as krakenbot.scanner.pairs (default: top 50 liquid USD spot pairs)."""
    from krakenbot.scanner import liquid_usd_pairs
    return liquid_usd_pairs(client, limit=limit)


def _path(pair: str, interval: int) -> Path:
    safe = "".join(ch for ch in pair if ch.isalnum())
    return DATA_ROOT / "ohlc" / ("%s_%d.csv" % (safe, interval))



def trim_lookback(rows: list, interval: int, days=LOOKBACK_DAYS, now=None, warmup=None) -> list:
    """Keep closed bars in the last `days` plus a short indicator warmup.

    The on-disk cache may still hold up to MAX_ROWS (30 days). Evolve and
    the 7/14-day replay windows only need a two-week lookback.
    """
    if not rows or not days:
        return list(rows) if rows else []
    now = time.time() if now is None else now
    if warmup is None:
        warmup = WARMUP_BARS.get(interval, 80)
    t0 = now - float(days) * 86400 - int(warmup) * int(interval) * 60
    return [r for r in rows if int(r[0]) >= t0]


def load_csv(pair: str, interval: int) -> list:
    p = _path(pair, interval)
    if not p.exists():
        return []
    rows = []
    with p.open() as f:
        for r in csv.reader(f):
            if len(r) >= 8 and r[0] != "ts":
                rows.append([int(r[0])] + r[1:8])
    return rows


def save_csv(pair: str, interval: int, rows: list) -> None:
    require("fs.data")
    p = _path(pair, interval)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ts", "open", "high", "low", "close", "vwap", "volume", "count"])
        for r in rows:
            w.writerow(r[:8])
    os.replace(tmp, p)


def merge(old: list, new: list, interval: int, now: float) -> list:
    by_ts = {int(r[0]): r for r in old}
    for r in new:
        ts = int(r[0])
        if ts + interval * 60 <= now:      # closed bars only
            by_ts[ts] = [ts] + [str(x) for x in r[1:8]]
    rows = [by_ts[k] for k in sorted(by_ts)]
    return rows[-MAX_ROWS.get(interval, 8640):]


def fetch_pair(client, pair: str, interval: int, now=None) -> int:
    now = time.time() if now is None else now
    old = load_csv(pair, interval)
    res = client.public("OHLC", {"pair": pair, "interval": interval})
    key = next(k for k in res if k != "last")
    rows = merge(old, res[key], interval, now)
    save_csv(pair, interval, rows)
    return len(rows)


def fetch_spread(client, pair: str) -> float:
    """Median quoted spread fraction from the public Spread feed."""
    res = client.public("Spread", {"pair": pair})
    key = next(k for k in res if k != "last")
    fr = []
    for t, bid, ask in res[key][-200:]:
        b, a = float(bid), float(ask)
        if b > 0 and a >= b:
            fr.append((a - b) / ((a + b) / 2))
    return statistics.median(fr) if fr else 0.002


def slippage_for(spread_frac: float) -> float:
    return min(MAX_SLIP, max(MIN_SLIP, spread_frac / 2.0))


def cache_bytes() -> int:
    total = 0
    for dirpath, _, files in os.walk(DATA_ROOT):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(dirpath, fn))
            except OSError:
                pass
    return total


def enforce_cap() -> int:
    """Trim every CSV to half its rows until the cache is under the cap."""
    size = cache_bytes()
    rounds = 0
    while size > CACHE_CAP_BYTES and rounds < 6:
        for p in (DATA_ROOT / "ohlc").glob("*.csv"):
            pair, iv = p.stem.rsplit("_", 1)
            rows = load_csv(pair, int(iv))
            save_csv(pair, int(iv), rows[len(rows) // 2:])
        size = cache_bytes()
        rounds += 1
    return size


def refresh(client=None, pairs=None, log=print) -> dict:
    """Update the cache. Returns {"pairs": [...], "slippage": {...}, "errors": n}."""
    client = client or PublicClient()
    pairs = pairs or universe(client)
    slip = {}
    errors = 0
    for p in pairs:
        try:
            fetch_pair(client, p, 5)
            fetch_pair(client, p, 15)
            slip[p] = slippage_for(fetch_spread(client, p))
        except Exception as e:  # network or pair issue: skip it, keep going
            errors += 1
            log("data: skip %s (%s)" % (p, type(e).__name__))
    meta = {"pairs": pairs, "slippage": slip, "updated": time.time(), "errors": errors}
    require("fs.data")
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    (DATA_ROOT / "meta.json").write_text(json.dumps(meta, indent=1))
    try:
        from krakenbot.fear_greed import refresh_history
        refresh_history()
    except Exception as e:
        log("data: fear_greed history skipped (%s)" % type(e).__name__)
    meta["cache_bytes"] = enforce_cap()
    return meta


def load_meta() -> dict:
    p = DATA_ROOT / "meta.json"
    return json.loads(p.read_text()) if p.exists() else {}
