"""Data cache for evolutionary backtesting and walk-forward optimization.

Fetches public OHLC and Trades from Kraken for liquid USD pairs across
intervals (5m, 15m, 1h, 1d) without API keys, enforcing strict on-disk
storage caps under data/history.
"""

from __future__ import annotations

import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

HISTORY_DIR = os.path.expanduser(
    os.getenv("CIOS_HISTORY_DIR", "~/cios/data/history")
)
LEGACY_OHLC_DIR = os.path.expanduser(
    os.getenv("CIOS_OHLC_DIR", "~/cios/data/ohlc")
)
CACHE_CAP_BYTES = 500 * 1024 * 1024  # 500 MB hard ceiling

PUBLIC_API_URL = "https://api.kraken.com/0/public"
USER_AGENT = "cios-kraken-bot/1.0 (paper-only)"

LIQUID_USD_PAIRS = (
    "XXBTZUSD",
    "XETHZUSD",
    "SOLUSD",
    "ADAUSD",
    "AVAXUSD",
    "DOTUSD",
    "LINKUSD",
    "MATICUSD",
    "XRPUSD",
    "DOGEUSD",
    "LTCUSD",
    "BCHUSD",
    "UNIUSD",
    "ATOMUSD",
    "NEARUSD",
)

INTERVAL_MAP = {
    "5m": 5,
    "15m": 15,
    "1h": 60,
    "1d": 1440,
}


def _ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def enforce_cap(directory: str = HISTORY_DIR, cap_bytes: int = CACHE_CAP_BYTES) -> None:
    """Prunes oldest cache files in directory when total size exceeds cap_bytes."""
    if not os.path.exists(directory):
        return
    entries: List[Tuple[float, int, str]] = []
    total_size = 0
    for root, _, files in os.walk(directory):
        for f in files:
            fp = os.path.join(root, f)
            try:
                st = os.stat(fp)
                total_size += st.st_size
                entries.append((st.st_mtime, st.st_size, fp))
            except OSError:
                continue
    if total_size <= cap_bytes:
        return
    entries.sort(key=lambda x: x[0])  # oldest mtime first
    for _, sz, fp in entries:
        try:
            os.remove(fp)
            total_size -= sz
        except OSError:
            pass
        if total_size <= cap_bytes:
            break


def _kraken_public_get(endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
    query = urllib.parse.urlencode(params)
    url = f"{PUBLIC_API_URL}/{endpoint}?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read()
    data = json.loads(raw.decode("utf-8"))
    if data.get("error"):
        raise RuntimeError(f"Kraken public API error: {data['error']}")
    return data.get("result", {})


def _history_file_path(pair: str, interval_str: str) -> str:
    _ensure_dir(HISTORY_DIR)
    safe_pair = pair.replace("/", "").upper()
    return os.path.join(HISTORY_DIR, f"{safe_pair}_{interval_str}.csv")


def load_cached_ohlc(pair: str, interval_str: str) -> List[List[float]]:
    """Loads cached OHLC data rows: [time, open, high, low, close, vwap, volume, count]."""
    path = _history_file_path(pair, interval_str)
    if not os.path.exists(path):
        legacy = os.path.join(LEGACY_OHLC_DIR, f"{pair.replace('/', '').upper()}_{interval_str}.csv")
        if os.path.exists(legacy):
            path = legacy
        else:
            return []
    rows: List[List[float]] = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header:
                return []
            for r in reader:
                if len(r) >= 6:
                    rows.append([float(x) for x in r[:8]])
    except Exception:
        return []
    return rows


def save_cached_ohlc(pair: str, interval_str: str, rows: List[List[float]]) -> None:
    """Writes OHLC rows to disk atomically, enforcing disk cap."""
    if not rows:
        return
    path = _history_file_path(pair, interval_str)
    tmp_path = f"{path}.tmp.{os.getpid()}"
    _ensure_dir(os.path.dirname(path))
    with open(tmp_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "open", "high", "low", "close", "vwap", "volume", "count"])
        for r in rows:
            writer.writerow(r)
    os.replace(tmp_path, path)
    enforce_cap(HISTORY_DIR, CACHE_CAP_BYTES)


def _merge_ohlc(existing: List[List[float]], incoming: List[List[float]]) -> List[List[float]]:
    by_ts: Dict[int, List[float]] = {}
    for row in existing:
        by_ts[int(row[0])] = row
    for row in incoming:
        by_ts[int(row[0])] = row
    sorted_ts = sorted(by_ts.keys())
    return [by_ts[ts] for ts in sorted_ts]


def fetch_ohlc(pair: str, interval: str = "1h", since: Optional[int] = None) -> List[List[float]]:
    """Fetches closed OHLC bars from Kraken public endpoint and merges with disk cache."""
    interval_min = INTERVAL_MAP.get(interval, 60)
    cached = load_cached_ohlc(pair, interval)
    last_ts = int(cached[-1][0]) if cached else since

    params: Dict[str, Any] = {"pair": pair, "interval": interval_min}
    if last_ts is not None:
        params["since"] = last_ts

    res = _kraken_public_get("OHLC", params)
    pair_key = next((k for k in res.keys() if k != "last"), None)
    if not pair_key:
        return cached

    raw_bars = res[pair_key]
    # Drop incomplete current bar if it equals the 'last' pointer or time.time()
    now_sec = time.time()
    closed_bars: List[List[float]] = []
    for b in raw_bars:
        ts = float(b[0])
        if ts + (interval_min * 60) <= now_sec:
            closed_bars.append([
                ts,
                float(b[1]),
                float(b[2]),
                float(b[3]),
                float(b[4]),
                float(b[5]),
                float(b[6]),
                float(b[7]),
            ])

    merged = _merge_ohlc(cached, closed_bars)
    save_cached_ohlc(pair, interval, merged)
    return merged


def fetch_recent_trades(pair: str, since: Optional[int] = None) -> Tuple[List[Dict[str, Any]], int]:
    """Fetches recent public trades to backfill or augment spans."""
    params: Dict[str, Any] = {"pair": pair}
    if since is not None:
        params["since"] = since
    res = _kraken_public_get("Trades", params)
    last = int(res.get("last", 0))
    pair_key = next((k for k in res.keys() if k != "last"), None)
    trades: List[Dict[str, Any]] = []
    if pair_key and pair_key in res:
        for t in res[pair_key]:
            trades.append({
                "price": float(t[0]),
                "volume": float(t[1]),
                "time": float(t[2]),
                "side": t[3],
                "order_type": t[4],
            })
    return trades, last


def slippage_for(pair: str) -> float:
    """Calculates slippage from current public spread or falls back to safe default."""
    try:
        res = _kraken_public_get("Spread", {"pair": pair})
        pair_key = next((k for k in res.keys() if k != "last"), None)
        if pair_key and res[pair_key]:
            last_spread = res[pair_key][-1]
            bid = float(last_spread[1])
            ask = float(last_spread[2])
            if bid > 0 and ask >= bid:
                mid = (bid + ask) / 2.0
                half_spread = (ask - bid) / (2.0 * mid)
                return max(0.0002, min(half_spread, 0.005))
    except Exception:
        pass
    return 0.0006  # Default 6 bps slippage


def sync_multi_year_history(pairs: Tuple[str, ...] = LIQUID_USD_PAIRS) -> None:
    """Pre-populates daily (1440) and 1-hour (60) caches for all liquid USD pairs."""
    _ensure_dir(HISTORY_DIR)
    for pair in pairs:
        for interval in ("1d", "1h", "15m", "5m"):
            try:
                fetch_ohlc(pair, interval=interval)
                time.sleep(0.5)  # respectful public rate limit
            except Exception:
                continue
    enforce_cap(HISTORY_DIR, CACHE_CAP_BYTES)
