"""Lexicon-based news sentiment scoring for the CIOS paper-trading bots.

Pure stdlib. No external models, no network, no keys. This is the *scoring*
half of the news pipeline: it turns raw intel items (headlines / RSS text /
macro headlines) into per-asset sentiment numbers that the event study
(:mod:`botlib.event_study`) and the news strategy (:mod:`botlib.news_strategy`)
can learn from and trade on (paper only).

Design notes
------------
* Finance-tuned word/phrase list with per-term weights. A term's weight is
  its directional strength, not a probability.
* Negation handling: a negator ("not", "no", "never", "fails to", ...) within
  the three words before a matched term flips that term's sign.
* ``score_text`` returns a dict with ``score`` in [-1, 1], a ``label`` and a
  ``magnitude`` (how much sentiment-bearing content was present, regardless
  of direction), plus the matched ``terms`` and detected ``kinds`` so callers
  can audit *why* a headline scored the way it did.
* Kinds reuse the names the existing intel pipeline already uses, so the
  event study can group by kind without translation:
  webintel event names (``hack``, ``regulatory_neg``, ``listing``,
  ``upgrade``, ``outage``, ``unlock``, ``bullish``, ``bearish``, ...) and
  macro headline names (``etf_flow``, ``fed``, ``inflation``, ``risk_on``,
  ``risk_off``).
* ``load_intel_items`` reads the intel pipeline's *actual* on-disk outputs
  (``webintel-history.jsonl``, the kraken bus sqlite db, generic JSONL and
  ``fear_greed.json``) into the common item dict
  ``{ts, source, title, text, assets, kinds, score, aggregate, n}``.
  Items that arrive pre-scored (webintel aggregates) keep their score; raw
  headlines get scored here.
"""

from __future__ import annotations

import json
import math
import os
import re
import sqlite3
from pathlib import Path

# ---------------------------------------------------------------- lexicon
# term -> weight. Positive = bullish / risk-on, negative = bearish / risk-off.
# Phrases are matched before single words (longest first) so e.g. "rate cut"
# wins over a bare "cut".
LEXICON = {
    # --- strong directional market moves ---
    "crash": -0.9, "crashes": -0.9, "crashed": -0.9, "crashing": -0.9,
    "surge": 0.6, "surges": 0.6, "surged": 0.6, "surging": 0.6,
    "soar": 0.6, "soars": 0.6, "soared": 0.6, "soaring": 0.6,
    "plunge": -0.7, "plunges": -0.7, "plunged": -0.7, "plunging": -0.7,
    "tumble": -0.6, "tumbles": -0.6, "tumbled": -0.6,
    "slump": -0.6, "slumps": -0.6, "slumped": -0.6,
    "rally": 0.6, "rallies": 0.6, "rallied": 0.6, "rallying": 0.6,
    "sell-off": -0.7, "selloff": -0.7, "sell off": -0.7,
    "record high": 0.7, "all-time high": 0.7, "all time high": 0.7,
    "record low": -0.7, "all-time low": -0.7, "all time low": -0.7,
    "breakout": 0.5, "breaks out": 0.5, "breakdown": -0.5,
    "rebound": 0.4, "rebounds": 0.4, "recovery": 0.3, "recovering": 0.3,
    "gains": 0.3, "gained": 0.3, "climbs": 0.3, "climbed": 0.3,
    "decline": -0.3, "declines": -0.3, "declined": -0.3,
    "drop": -0.3, "drops": -0.3, "dropped": -0.3, "falls": -0.25, "fell": -0.25,
    "dip": -0.2, "dips": -0.2, "correction": -0.3,
    # --- flows / ETF / institutional ---
    "etf approval": 0.8, "etf approved": 0.8, "etf inflows": 0.5,
    "inflows": 0.4, "inflow": 0.4, "outflows": -0.4, "outflow": -0.4,
    "institutional buying": 0.4, "whale buying": 0.4, "accumulation": 0.4,
    "accumulating": 0.4, "whale selling": -0.4, "distribution": -0.3,
    "etf": 0.15,
    # --- rates / central banks / macro ---
    "rate cut": 0.6, "rate cuts": 0.6, "rate hike": -0.6, "rate hikes": -0.6,
    "dovish": 0.5, "hawkish": -0.5, "soft landing": 0.5,
    "inflation": -0.4, "inflation cools": 0.3, "inflation eases": 0.3,
    "recession": -0.8, "recession fears": -0.7,
    "cpi": -0.15, "interest rates": -0.1,
    "tariff": -0.4, "tariffs": -0.4,
    # --- regulation / legal ---
    "sec sues": -0.7, "sec lawsuit": -0.7, "lawsuit": -0.6, "sued": -0.5,
    "ban": -0.7, "banned": -0.7, "bans": -0.7, "crackdown": -0.6,
    "sanction": -0.5, "sanctions": -0.5, "investigation": -0.4,
    "investigated": -0.4, "charged": -0.5, "charges": -0.4,
    "approval": 0.5, "approved": 0.4, "approves": 0.4,
    "green light": 0.5, "legal clarity": 0.5, "cleared": 0.3,
    "delist": -0.8, "delisted": -0.8, "delisting": -0.8,
    "listing": 0.5, "listed": 0.4, "lists": 0.4,
    # --- security / incidents ---
    "hack": -0.9, "hacked": -0.9, "hacker": -0.7, "exploit": -0.8,
    "exploited": -0.8, "breach": -0.7, "breached": -0.7,
    "stolen": -0.7, "drained": -0.7, "attack": -0.6, "attacked": -0.6,
    "outage": -0.5, "halted": -0.5, "downtime": -0.4,
    "bankrupt": -0.8, "bankruptcy": -0.8, "default": -0.7, "defaults": -0.7,
    "liquidation": -0.5, "liquidations": -0.5, "margin call": -0.5,
    # --- crypto-native ---
    "token unlock": -0.4, "unlock": -0.3, "unlocks": -0.3,
    "upgrade": 0.3, "mainnet": 0.3, "hard fork": 0.3, "launch": 0.3,
    "launches": 0.3, "launched": 0.3, "partnership": 0.3, "partners": 0.2,
    "adoption": 0.4, "halving": 0.3,
    "bullish": 0.5, "bearish": -0.5, "optimism": 0.3, "optimistic": 0.3,
    "fear": -0.3, "panic": -0.5, "euphoria": 0.4, "greed": 0.3,
    "warning": -0.3, "warns": -0.3, "downgrade": -0.5, "downgraded": -0.5,
    "upgrade rating": 0.4,
    "beats expectations": 0.6, "beat expectations": 0.6, "beat": 0.4,
    "misses expectations": -0.6, "missed expectations": -0.6, "miss": -0.4,
    "growth": 0.2, "growing": 0.2, "expands": 0.2, "expansion": 0.2,
    "war": -0.5, "conflict": -0.3,
}

NEGATORS = {"not", "no", "never", "n't", "without", "fails", "failed",
            "fail", "unlikely", "denies", "denied", "rejects", "rejected",
            "avoids", "avoids", "lack", "lacks"}

# |score| at or below this is treated as neutral (same threshold as the
# event study uses for hit-rate exclusion).
NEUTRAL_EPS = 0.05

# kind -> regexes. Names match webintel EVENTS + macrointel HEADLINE_RE.
KIND_PATTERNS = {
    "hack": [r"\b(hack\w*|exploit\w*|breach\w*|drain\w*|stolen|attack\w*)\b"],
    "regulatory_neg": [r"\b(sec sues|lawsuit|ban\w*|crackdown|charged|sanction\w*|investigat\w*)\b"],
    "regulatory_pos": [r"\b(etf approv\w*|approves?|legal clarity|green ?light\w*)\b"],
    "etf_flow": [r"\betfs?\b.*\b(inflows?|outflows?|flows?)\b",
                 r"\b(inflows?|outflows?)\b.*\betfs?\b"],
    "fed": [r"\b(fed|fomc|powell|rate (cut|hike)s?)\b"],
    "inflation": [r"\b(cpi|inflation|pce)\b"],
    "risk_off": [r"\b(sell-?off|recession|plunge|crash|tariff|war|default)\b"],
    "risk_on": [r"\b(rally|record high|soft landing|rate cut)\b"],
    "listing": [r"\b(lists?|listing|listed|will list|adds? support)\b"],
    "delisting": [r"\b(delist\w*|suspend\w* trading|removes? support)\b"],
    "unlock": [r"\b(token unlock\w*|unlocks?|vesting)\b"],
    "upgrade": [r"\b(upgrade|mainnet|hard ?fork|release[sd]?|launch\w*)\b"],
    "outage": [r"\b(outage|halt\w*|downtime|degraded)\b"],
    "bullish": [r"\b(surge\w*|rall(y|ies)|soar\w*|record high|breakout|inflows?)\b"],
    "bearish": [r"\b(plunge\w*|crash\w*|slump\w*|tumble\w*|outflows?|sell-?off)\b"],
    "earnings": [r"\b(earnings|beats? expectations|miss(es|ed)? expectations)\b"],
    "fear_greed": [r"\bfear (and|&) greed\b"],
}
KIND_RE = {k: [re.compile(p, re.I) for p in ps] for k, ps in KIND_PATTERNS.items()}

# Coin/pair aliases for matching items to an asset. Kraken pair codes plus
# plain words; forex majors by currency code (EUR_USD matches "euro"/"eur").
ALIASES = {
    "XXBTZUSD": ["bitcoin", "btc"], "XETHZUSD": ["ethereum", "eth", "ether"],
    "XXRPZUSD": ["xrp", "ripple"], "XZECZUSD": ["zcash", "zec"],
    "SOLUSD": ["solana", "sol"], "HYPEUSD": ["hyperliquid", "hype"],
    "NEARUSD": ["near protocol", "near"], "XXMRZUSD": ["monero", "xmr"],
    "SUIUSD": ["sui"], "XXLMZUSD": ["stellar", "xlm"],
    "XDGUSD": ["dogecoin", "doge"], "ADAUSD": ["cardano", "ada"],
    "LINKUSD": ["chainlink", "link"], "TAOUSD": ["bittensor", "tao"],
    "QNTUSD": ["quant", "qnt"],
    "EUR_USD": ["euro", "eur"], "GBP_USD": ["pound", "sterling", "gbp"],
    "USD_JPY": ["yen", "jpy"], "USD_CHF": ["franc", "chf"],
    "AUD_USD": ["australian dollar", "aud"], "USD_CAD": ["canadian dollar", "cad"],
    "NZD_USD": ["new zealand dollar", "nzd"],
}

# Pre-compiled lexicon patterns, longest phrase first so phrases win over
# their component words.
_LEXICON_RES = sorted(
    ((re.compile(r"\b" + re.escape(term) + r"\b", re.I), term, w)
     for term, w in LEXICON.items()),
    key=lambda t: -len(t[1]),
)


def _words_before(text, start, n=3):
    """The n words immediately before character offset ``start``."""
    return re.findall(r"[a-z']+", text[:start].lower())[-n:]


def detect_kinds(text):
    """Kind labels for a headline/text (may be several, may be empty)."""
    if not text:
        return []
    return [k for k, rxs in KIND_RE.items() if any(rx.search(text) for rx in rxs)]


def score_text(text):
    """Score one headline/text.

    Returns ``{'score': float in [-1, 1], 'label': 'positive'|'negative'|
    'neutral', 'magnitude': float in [0, 1], 'terms': [...], 'kinds': [...]}``.
    ``score`` is the signed sum of matched term weights, compressed by /2
    and clipped; ``magnitude`` is the unsigned amount of sentiment-bearing
    content (0 = no sentiment terms at all). A negator within the three
    words before a term flips that term's sign.
    """
    if not text:
        return {"score": 0.0, "label": "neutral", "magnitude": 0.0,
                "terms": [], "kinds": []}
    low = text.lower()
    raw = 0.0
    mag = 0.0
    terms = []
    used = []  # (start, end) spans already claimed by a longer phrase
    for rx, term, weight in _LEXICON_RES:
        for m in rx.finditer(low):
            s, e = m.span()
            if any(s < ue and e > us for us, ue in used):
                continue  # overlapped by a longer phrase already counted
            used.append((s, e))
            w = weight
            if any(word in NEGATORS for word in _words_before(low, s)):
                w = -w
            raw += w
            mag += abs(w)
            terms.append((term, round(w, 3)))
    score = max(-1.0, min(1.0, raw / 2.0))
    magnitude = max(0.0, min(1.0, mag / 2.0))
    label = "positive" if score >= 0.08 else ("negative" if score <= -0.08 else "neutral")
    return {"score": round(score, 4), "label": label,
            "magnitude": round(magnitude, 4), "terms": terms,
            "kinds": detect_kinds(text)}


def _sign_matching_kind(kinds, score):
    """First kind whose direction matches ``score``'s sign, else first kind."""
    if not kinds:
        return "general"
    if score > NEUTRAL_EPS:
        good = POS_KINDS
    elif score < -NEUTRAL_EPS:
        good = NEG_KINDS
    else:
        return kinds[0]
    for k in kinds:
        if k in good:
            return k
    return kinds[0]


# Kinds whose direction is (usually) bullish / bearish, for attribution.
POS_KINDS = {"listing", "regulatory_pos", "upgrade", "bullish", "risk_on",
             "etf_flow"}
NEG_KINDS = {"hack", "regulatory_neg", "bearish", "delisting", "outage",
             "unlock", "risk_off"}


def _item_matches_asset(item, asset):
    """True if an intel item is about ``asset`` (pair code, alias or None)."""
    if asset is None:
        return True
    want = str(asset).upper()
    assets = [str(a).upper() for a in (item.get("assets") or [])]
    if want in assets:
        return True
    # Alias words in the text/title, e.g. "bitcoin" -> XXBTZUSD.
    aliases = ALIASES.get(want, [str(asset).lower()])
    hay = ((item.get("title") or "") + " " + (item.get("text") or "")).lower()
    return any(re.search(r"\b" + re.escape(a.lower()) + r"\b", hay) for a in aliases)


def _score_item(item):
    """Score of one item: pre-scored aggregates keep their score, else lexicon."""
    if item.get("score") is not None:
        try:
            return max(-1.0, min(1.0, float(item["score"])))
        except (TypeError, ValueError):
            pass
    text = ((item.get("title") or "") + ". " + (item.get("text") or "")).strip(". ")
    return score_text(text)["score"]


def aggregate_sentiment(items, asset, window=3600, bar_seconds=None,
                        start=None, end=None):
    """Aggregate scored items per asset into a sentiment series.

    Buckets items into bars of ``bar_seconds`` (default ``window``) seconds
    and returns ``{bar_ts: score}`` where ``bar_ts`` is the bar start (epoch
    seconds) and ``score`` is the mean item score in that bar, or 0.0 when
    the bar has no news. Bars span ``start``..``end`` (defaults: first/last
    matching item, floored/ceiled to the bar grid).
    """
    bar = int(bar_seconds or window)
    if bar <= 0:
        raise ValueError("bar_seconds must be positive")
    scored = []
    for it in items:
        if not _item_matches_asset(it, asset):
            continue
        ts = it.get("ts")
        if ts is None:
            continue
        scored.append((float(ts), _score_item(it)))
    if not scored:
        return {}
    lo = math.floor((start if start is not None else min(t for t, _ in scored)) / bar) * bar
    hi = math.floor((end if end is not None else max(t for t, _ in scored)) / bar) * bar
    buckets = {}
    for ts, s in scored:
        b = math.floor(ts / bar) * bar
        buckets.setdefault(b, []).append(s)
    return {b: round(sum(v) / len(v), 4) if v else 0.0
            for b, v in ((b, buckets.get(b, [])) for b in range(lo, hi + 1, bar))}


def aggregate_events(items, asset):
    """Items about ``asset`` as event-study events: [(ts, score, kind)].

    Kind is the first detected kind (or the first pre-scored event kind);
    items with no kind get kind ``"general"``. Pre-scored aggregates
    (webintel history lines) carry their per-pair score and event list.
    """
    events = []
    for it in items:
        if not _item_matches_asset(it, asset):
            continue
        ts = it.get("ts")
        if ts is None:
            continue
        score = _score_item(it)
        kinds = list(it.get("kinds") or [])
        if not kinds:
            kinds = detect_kinds((it.get("title") or "") + " " + (it.get("text") or ""))
        # Pre-scored aggregates mix several kinds; attribute the event to
        # the first kind whose direction matches the aggregate score's sign,
        # so a net-bearish run is not filed under a bullish kind (and vice
        # versa). Falls back to the first kind when none matches.
        kind = _sign_matching_kind(kinds, score)
        events.append((float(ts), score, kind))
    events.sort(key=lambda e: e[0])
    return events


# ---------------------------------------------------------------- loaders
def _read_webintel_history(path):
    """webintel-history.jsonl: one aggregate line per intel run."""
    items = []
    for line in Path(path).read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        ts = row.get("ts")
        if ts is None:
            continue
        for pair, c in (row.get("coins") or {}).items():
            if not isinstance(c, dict) or not c.get("n"):
                continue
            items.append({"ts": float(ts), "source": "webintel-history",
                          "title": "", "text": "",
                          "assets": [pair], "kinds": list(c.get("events") or []),
                          "score": c.get("score"), "aggregate": True,
                          "n": c.get("n")})
        fg = row.get("fear_greed")
        if fg is not None:
            try:
                items.append({"ts": float(ts), "source": "fear_greed",
                              "title": "", "text": "Fear & Greed %s" % fg,
                              "assets": [], "kinds": ["fear_greed"],
                              "score": (float(fg) - 50.0) / 50.0,
                              "aggregate": True, "n": 1})
            except (TypeError, ValueError):
                pass
    return items


def _read_generic_jsonl(path):
    items = []
    for line in Path(path).read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict):
            continue
        ts = row.get("ts") or row.get("timestamp") or row.get("time")
        if ts is None:
            continue
        try:
            ts = float(ts)
        except (TypeError, ValueError):
            continue
        assets = row.get("assets") or row.get("pairs") or row.get("coins") or []
        if isinstance(assets, dict):
            assets = list(assets)
        items.append({"ts": ts, "source": str(row.get("source") or Path(path).stem),
                      "title": str(row.get("title") or ""),
                      "text": str(row.get("text") or row.get("body") or row.get("summary") or ""),
                      "assets": [str(a) for a in assets],
                      "kinds": list(row.get("kinds") or row.get("events") or []),
                      "score": row.get("score"),
                      "aggregate": bool(row.get("aggregate", False)),
                      "n": row.get("n", 1)})
    return items


def _read_bus_db(path):
    """Kraken research bus sqlite db: research.webintel / research.macro rows."""
    items = []
    try:
        con = sqlite3.connect("file:%s?mode=ro" % Path(path), uri=True)
    except sqlite3.Error:
        return items
    try:
        rows = con.execute(
            "SELECT topic, ts, payload FROM messages "
            "WHERE topic IN ('research.webintel', 'research.macro') "
            "ORDER BY ts").fetchall()
    except sqlite3.Error:
        return items
    finally:
        con.close()
    for topic, ts, payload in rows:
        try:
            p = json.loads(payload)
        except (TypeError, ValueError):
            continue
        if topic == "research.webintel":
            for pair, c in (p.get("coins") or {}).items():
                if not isinstance(c, dict) or not c.get("n"):
                    continue
                items.append({"ts": float(ts), "source": "bus:research.webintel",
                              "title": "", "text": "", "assets": [pair],
                              "kinds": list(c.get("events") or []),
                              "score": c.get("score"), "aggregate": True,
                              "n": c.get("n")})
        else:  # research.macro: regime + headline kind counts, no per-item text
            heads = (p.get("summary") or p.get("headlines") or {})
            if isinstance(heads, dict):
                kinds = [k for k, v in heads.items()
                         if isinstance(v, (int, float)) and v]
            else:
                kinds = []
            items.append({"ts": float(ts), "source": "bus:research.macro",
                          "title": "", "text": "macro regime %s" % (p.get("regime") or {}),
                          "assets": [], "kinds": kinds or ["macro"],
                          "score": None, "aggregate": True, "n": 1})
    return items


def _read_fear_greed_json(path):
    try:
        d = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return []
    if not isinstance(d, dict):
        return []
    out = []
    if "value" in d and "ts" in d:  # current snapshot
        try:
            out.append({"ts": float(d["ts"]), "source": "fear_greed",
                        "title": "", "text": "Fear & Greed %s" % d["value"],
                        "assets": [], "kinds": ["fear_greed"],
                        "score": (float(d["value"]) - 50.0) / 50.0,
                        "aggregate": True, "n": 1})
        except (TypeError, ValueError):
            pass
    values = d.get("values") or {}
    if isinstance(values, dict):  # daily history {unixday: value}
        for day, val in values.items():
            try:
                out.append({"ts": float(day) * 86400.0, "source": "fear_greed-history",
                            "title": "", "text": "Fear & Greed %s" % val,
                            "assets": [], "kinds": ["fear_greed"],
                            "score": (float(val) - 50.0) / 50.0,
                            "aggregate": True, "n": 1})
            except (TypeError, ValueError):
                continue
    return out


def load_intel_items(path_or_dir):
    """Read the intel pipeline's outputs into common item dicts.

    Accepts a file (``webintel-history.jsonl``, a ``bus.db`` sqlite file, a
    generic ``.jsonl``, or ``fear_greed.json``) or a directory, in which
    case every recognised file under it is read. Returns items sorted by
    ``ts``. Each item: ``{ts, source, title, text, assets, kinds, score,
    aggregate, n}``; ``score`` is None for raw headlines (score them with
    :func:`score_text`) and set for pre-scored aggregates.
    """
    p = Path(path_or_dir)
    files = []
    if p.is_dir():
        for name in ("webintel-history.jsonl", "bus.db", "fear_greed.json"):
            fp = p / name
            if fp.exists():
                files.append(fp)
        files += sorted(p.glob("*.jsonl"))
        files = sorted(set(files))
    elif p.exists():
        files = [p]
    else:
        return []
    items = []
    for fp in files:
        name = fp.name
        try:
            if name == "webintel-history.jsonl":
                items += _read_webintel_history(fp)
            elif name == "bus.db" or fp.suffix == ".db":
                items += _read_bus_db(fp)
            elif name == "fear_greed.json":
                items += _read_fear_greed_json(fp)
            elif fp.suffix == ".jsonl":
                items += _read_generic_jsonl(fp)
            elif fp.suffix == ".json":
                items += _read_fear_greed_json(fp)
        except OSError:
            continue
    items.sort(key=lambda i: i["ts"])
    return items


def default_intel_paths():
    """Where the intel pipeline's outputs live on the Ubuntu worker."""
    home = Path(os.environ.get("CIOS") or Path.home() / "cios")
    return [home / "state" / "kraken-intel" / "webintel-history.jsonl",
            home / "state" / "kraken-bus" / "bus.db",
            home / "krakenbot" / "data" / "fear_greed.json",
            home / "data" / "fng_history.json"]
