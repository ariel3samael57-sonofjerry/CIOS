"""Select the tradable pair universe.

Default: the 50 most liquid online Kraken USD spot pairs, ranked by
24h notional volume (Ticker 24h volume * 24h VWAP) in USD. Stablecoin-vs-USD
and fiat-vs-USD pairs are excluded. Dark-pool (.d) markets are skipped.

This restores the pre-2026-11-16 paper-bot universe size (`out[:50]`)
while keeping the later liquid-USD ranking and exclusions. Override with
the CIOS_UNIVERSE_LIMIT environment variable.

The ranked list is cached (default 1 hour) so the paper loop does not
call Ticker on every poll. krakenbot.evolve.data.universe uses this same
function, so backtests scan the same universe as the paper bot.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

USD_QUOTES = frozenset({"ZUSD", "USD"})

# Bases we never trade against USD: dollar stables and fiat / tokenized fiat.
# Required exclusions: USDT, USDC, DAI, PYUSD, EUR, GBP. The rest are the
# same class of market (other USD stables and fiat) so they cannot crowd out
# the crypto USD book.
EXCLUDED_BASES = frozenset({
    "USDT", "USDC", "DAI", "PYUSD",
    "USDS", "USDP", "TUSD", "BUSD", "GUSD", "FDUSD", "RLUSD",
    "USD1", "USDD", "USDG", "USDQ", "USDR", "AUSD",
    "EUR", "ZEUR", "GBP", "ZGBP", "AUD", "ZAUD", "CAD", "ZCAD",
    "JPY", "ZJPY", "CHF", "ZCHF",
    "QCAD", "TGBP", "EURC", "EURCV", "EUROP",
})

DEFAULT_LIMIT = 50
CACHE_TTL = 3600
CACHE_PATH = Path(os.environ.get("CIOS_UNIVERSE_PATH", "data/universe.json"))

# Last-resort snapshot if both the live rank and the on-disk cache fail.
# Ranked 2026-11-16 from Kraken public Ticker (24h USD notional).
FALLBACK = [
    "XXBTZUSD", "XETHZUSD", "XXRPZUSD", "XZECZUSD", "SOLUSD",
    "HYPEUSD", "XXMRZUSD", "XDGUSD", "ADAUSD", "NEARUSD",
    "NIGHTUSD", "ASTERUSD", "LINKUSD", "SUIUSD", "TAOUSD",
]

_mem = {"ts": 0.0, "pairs": [], "volumes": {}}


def clear_cache():
    """Reset the in-memory cache (used by tests)."""
    _mem["ts"] = 0.0
    _mem["pairs"] = []
    _mem["volumes"] = {}


def _requested_limit(limit=None) -> int:
    if limit is not None:
        return max(1, int(limit))
    env = os.environ.get("CIOS_UNIVERSE_LIMIT")
    if env not in (None, ""):
        return max(1, int(env))
    return DEFAULT_LIMIT


def _candidates(asset_pairs: dict) -> list:
    out = []
    for name, v in (asset_pairs or {}).items():
        if not isinstance(v, dict):
            continue
        if v.get("status") != "online":
            continue
        if ".d" in name.lower():
            continue
        if (v.get("quote") or "") not in USD_QUOTES:
            continue
        if (v.get("base") or "") in EXCLUDED_BASES:
            continue
        out.append((name, v.get("altname") or name))
    return out


def _usd_volume(ticker_row: dict) -> float:
    if not ticker_row:
        return 0.0
    try:
        vol = float(ticker_row["v"][1])
        vwap = float(ticker_row["p"][1]) if ticker_row.get("p") else 0.0
        last = float(ticker_row["c"][0]) if ticker_row.get("c") else 0.0
        return vol * (vwap or last)
    except (KeyError, IndexError, TypeError, ValueError):
        return 0.0


def rank_liquid_usd(asset_pairs: dict, ticker: dict, limit=None):
    """Pure function: return (names, volumes) ranked by 24h USD notional."""
    limit = _requested_limit(limit)
    scored = []
    for name, alt in _candidates(asset_pairs):
        row = (ticker or {}).get(name) or (ticker or {}).get(alt) or {}
        scored.append((_usd_volume(row), name))
    scored.sort(key=lambda item: item[0], reverse=True)
    top = scored[:limit]
    names = [n for _, n in top]
    volumes = {n: v for v, n in top}
    return names, volumes


def _cache_path(path=None) -> Path:
    if path is not None:
        return Path(path)
    return Path(os.environ.get("CIOS_UNIVERSE_PATH", "data/universe.json"))


def _save_cache(path: Path, names, volumes, source):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "ts": time.time(),
        "pairs": names,
        "volumes": volumes,
        "source": source,
        "limit": len(names),
    }
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, sort_keys=True))
    os.replace(tmp, path)
    return payload


def _load_cache(path: Path, ttl=None, now=None):
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    if not data.get("pairs"):
        return None
    if ttl is not None:
        now = time.time() if now is None else now
        if (now - float(data.get("ts") or 0)) > ttl:
            return None
    return data


def _fetch_ticker(api, names, batch=80):
    tick = {}
    if not names:
        return tick
    for i in range(0, len(names), batch):
        chunk = names[i:i + batch]
        part = api.public("Ticker", {"pair": ",".join(chunk)}) or {}
        tick.update(part)
    return tick


def liquid_usd_pairs(api, limit=None, ttl=CACHE_TTL, cache_path=None, now=None):
    """Return up to `limit` liquid USD pair names, with a 1-hour cache.

    A cache that holds fewer names than `limit` is treated as stale so a
    raise in DEFAULT_LIMIT (or CIOS_UNIVERSE_LIMIT) refreshes the list.
    """
    limit = _requested_limit(limit)
    now = time.time() if now is None else now
    path = _cache_path(cache_path)
    if _mem["pairs"] and (now - _mem["ts"]) < ttl and len(_mem["pairs"]) >= limit:
        return list(_mem["pairs"][:limit])
    disk = _load_cache(path, ttl=ttl, now=now)
    if disk and len(disk.get("pairs") or []) >= limit:
        _mem["ts"] = float(disk.get("ts") or now)
        _mem["pairs"] = list(disk["pairs"])
        _mem["volumes"] = dict(disk.get("volumes") or {})
        return list(disk["pairs"][:limit])
    try:
        asset_pairs = api.public("AssetPairs")
        cands = _candidates(asset_pairs)
        tick = _fetch_ticker(api, [n for n, _ in cands])
        names, volumes = rank_liquid_usd(asset_pairs, tick, limit=limit)
        if names:
            _save_cache(path, names, volumes, "ticker")
            _mem["ts"] = now
            _mem["pairs"] = list(names)
            _mem["volumes"] = volumes
            return list(names)
    except Exception:
        pass
    disk = _load_cache(path, ttl=None)
    if disk:
        _mem["ts"] = now
        _mem["pairs"] = list(disk["pairs"])
        _mem["volumes"] = dict(disk.get("volumes") or {})
        return list(disk["pairs"][:limit])
    return list(FALLBACK[:limit])


def pairs(api):
    """Universe used by the paper (and live) scanner loop."""
    return liquid_usd_pairs(api)
