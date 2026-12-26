"""Social-media and message-board sentiment for the CIOS paper-trading bots.

Extends the news-sentiment module (:mod:`botlib.sentiment`) to social
sources: X/Twitter, Reddit, Discord, Telegram public channels, StockTwits
and finance forums/message boards. Paper only — never live trading, never
real money.

Public sources only, free only, no logins, no paywall bypass. Respectful
rate (delays between requests + on-disk caching). If a source needs a login
or blocks automated access, do NOT fight it: the fetcher raises
:class:`SourceGapError` and the source is recorded in :data:`SOURCE_STATUS`
as a gap. Scrapers fail loudly (``FetchError``) on layout/API change
rather than silently returning wrong data.

Source status, verified from the Ubuntu worker 2026-11-28 ~14:40 UTC
---------------------------------------------------------------------
* **StockTwits public API** — WORKS, no key. ``api.stocktwits.com`` symbol
  streams return real message JSON (30 messages/stream). Primary working
  social source.
* **Telegram public channels** — WORKS for channels with the public
  preview enabled (``t.me/s/<channel>`` HTML parses: cointelegraph,
  BinanceAnnouncements all returned 20+ messages).
  Per-channel: CoinDesk has its preview disabled (join page only).
  whale_alert was DROPPED 2026-11-28: its preview is a stale snapshot
  (20 messages, all Mar 2020) and provides no value.
  Fragile HTML parsing — fails loudly if the markup changes.
* **Reddit** — SCRAPED, not OAuth (Adam, 2026-11-28: "Reddit keys
  are hard to get so I think we should scrape Reddit"). No key, no app.
  The fetcher tries the public JSON endpoint first, then falls back to
  an HTML scrape of old.reddit.com via the polite scraper (robots.txt
  checked, cached, rate-limited) — both feed the same item shape.
  GAP from this server (verified 2026-11-28): JSON, www HTML and old
  HTML all return 403 from the worker IP, AND robots.txt on both
  www.reddit.com and old.reddit.com is ``User-agent: * / Disallow: /``
  (all crawling disallowed), so the scraper correctly refuses to fetch.
  Do NOT fight the block. The social sentiment falls back to the
  working sources (StockTwits, Telegram). The scraper is implemented
  and works unchanged if the block lifts or the bots run from an
  unblocked IP.
* **X/Twitter** — GAP. No usable free API (agrees with the earlier data
  survey); the site returns a JS shell behind a login wall — no post
  text is retrievable without an account. Needs a paid API tier or a
  login; neither is used.
* **Discord** — GAP. Invite metadata is public but message content needs
  a login or a bot token; neither is used.
* **Forums / message boards** — PARTIAL. Bitcointalk's RSS feed is
  disabled by the site (HTTP 400, "disabled due to slowness").
  StockTwits doubles as the working message-board source, and
  :func:`fetch_forum_rss` works for any forum that still exposes RSS.

Scoring reuses the finance lexicon in :mod:`botlib.sentiment`
(:func:`~botlib.sentiment.score_text`) — the lexicon is NOT duplicated
here. A small social-slang overlay (``SOCIAL_SLANG``) covers terms the
news lexicon does not have (``moon``, ``rekt``, ``fud``, ``hodl`` ...);
it is an addition, not a copy.
"""

from __future__ import annotations

import bisect
import html as html_lib
from html.parser import HTMLParser
import json
import math
import re
import statistics
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

try:  # package import (botlib.social)
    from .sentiment import ALIASES, score_text
except ImportError:  # standalone import (tests / scripts on sys.path)
    from sentiment import ALIASES, score_text

try:  # package import (botlib.social) — polite robots-checked scraper
    from .scrapers import polite_get as _polite_get
except ImportError:  # standalone import (tests / scripts on sys.path)
    try:
        from scrapers import polite_get as _polite_get
    except ImportError:
        _polite_get = None

__all__ = [
    "SourceGapError", "FetchError", "SOURCE_STATUS", "SOCIAL_SLANG",
    "SUBREDDITS", "TELEGRAM_CHANNELS", "STOCKTWITS_SYMBOLS",
    "detect_assets", "score_social_items", "aggregate_social_sentiment",
    "detect_sentiment_shift", "social_signals", "generate_social_signals",
    "register_social_strategies", "parse_stocktwits_payload",
    "parse_telegram_html", "parse_reddit_payload", "parse_reddit_html",
    "fetch_stocktwits", "fetch_telegram_channel", "fetch_reddit",
    "fetch_reddit_html",
    "fetch_x", "fetch_discord", "fetch_forum_rss", "fetch_all_social",
    "check_source",
]

# ------------------------------------------------------------------ errors
class FetchError(RuntimeError):
    """A working source failed or changed shape — fail loudly, never guess."""


class SourceGapError(RuntimeError):
    """Source is not usable without a login / paid access / unblock.

    Raised instead of fighting the block. ``source`` names the gap;
    ``access_needed`` says what it would take.
    """

    def __init__(self, source, access_needed, detail=""):
        self.source = source
        self.access_needed = access_needed
        self.detail = detail
        super().__init__("%s: gap — %s. %s" % (source, access_needed, detail))


# ------------------------------------------------------------------ sources
SOURCE_STATUS = {
    "stocktwits": {"status": "working", "access": "none — public API, no key",
                   "gives": "per-symbol message streams (text, author, ts, "
                            "platform sentiment, likes)",
                   "checked": "2026-11-28"},
    "telegram": {"status": "working (per-channel)",
                 "access": "none — public t.me/s preview pages",
                 "gives": "public channel posts (text, ts); only channels "
                          "with preview enabled (CoinDesk disabled). "
                          "cointelegraph was current (Nov 27-28 2026). "
                          "whale_alert DROPPED 2026-11-28 (stale Mar 2020 "
                          "snapshot, no value).",
                 "checked": "2026-11-28"},
    "reddit": {"status": "gap — blocked",
               "access": "scraped (Adam 2026-11-28; no key, no OAuth app)",
               "gives": "subreddit new/hot posts (title-only from HTML)",
               "checked": "2026-11-28 — 403 from worker IP on www/old/api "
                          "JSON+HTML; robots.txt Disallow: / on www+old"},
    "x_twitter": {"status": "gap — no usable free API",
                  "access": "paid API tier or login — neither used",
                  "gives": "posts / search (unavailable)",
                  "checked": "2026-11-28 — JS shell behind login wall"},
    "discord": {"status": "gap — login required",
                "access": "login or bot token — neither used",
                "gives": "public channel messages (unavailable); invite "
                         "metadata only is public",
                "checked": "2026-11-28"},
    "forums": {"status": "partial",
               "access": "none where RSS is exposed; Bitcointalk RSS disabled",
               "gives": "forum threads via RSS where available; StockTwits "
                        "is the working message-board source",
               "checked": "2026-11-28"},
}

SUBREDDITS = ["CryptoCurrency", "Bitcoin", "ethereum", "wallstreetbets",
              "stocks", "investing", "Solana", "altcoin"]
# whale_alert DROPPED 2026-11-28 (stale Mar 2020 snapshot, no value).
TELEGRAM_CHANNELS = ["cointelegraph", "BinanceAnnouncements"]
STOCKTWITS_SYMBOLS = ["BTC.X", "ETH.X", "SOL.X", "XRP.X", "DOGE.X"]

USER_AGENT = "CIOS-research-bot/0.1 (public data only; contact: CIOS project)"
DEFAULT_PAUSE_S = 2.0   # respectful delay between requests to one host
DEFAULT_CACHE_DIR = Path("/root/cios/state/social-cache")

# ------------------------------------------------------------------ slang
# Social-only terms the news lexicon does not cover. Overlay only: the
# base score still comes from sentiment.score_text.
SOCIAL_SLANG = {
    "to the moon": 0.7, "moon": 0.6, "mooning": 0.6,
    "hodl": 0.3, "hodling": 0.3, "diamond hands": 0.4,
    "paper hands": -0.3, "rekt": -0.7, "fud": -0.5,
    "pump": 0.4, "pumping": 0.4, "dump": -0.4, "dumping": -0.4,
    "wagmi": 0.5, "ngmi": -0.5, "gm": 0.1,
    "bull run": 0.5, "bear market": -0.5,
    "buy the dip": 0.3, "btd": 0.3,
    "ath": 0.4, "all time high": 0.7,  # "ath" is slang; phrase already in lexicon
    "rug": -0.8, "rugpull": -0.8, "rug pull": -0.8,
    "scam": -0.7, "ponzi": -0.8,
    "100x": 0.5, "10x": 0.4,
    "bearish af": -0.6, "bullish af": 0.6,
    "send it": 0.4, "lfg": 0.4,
}
_SLANG_RES = sorted(
    ((re.compile(r"\b" + re.escape(t) + r"\b", re.I), t, w)
     for t, w in SOCIAL_SLANG.items()),
    key=lambda t: -len(t[1]),
)

# $BTC-style cashtags -> pair code (sentiment.ALIASES has no cashtags).
CASHTAGS = {"BTC": "XXBTZUSD", "ETH": "XETHZUSD", "XRP": "XXRPZUSD",
            "SOL": "SOLUSD", "DOGE": "XDGUSD", "ADA": "ADAUSD",
            "LINK": "LINKUSD", "ZEC": "XZECZUSD", "XMR": "XXMRZUSD",
            "NEAR": "NEARUSD", "SUI": "SUIUSD", "XLM": "XXLMZUSD",
            "HYPE": "HYPEUSD", "TAO": "TAOUSD", "QNT": "QNTUSD"}

_STOPWORDS = set("""a an the and or of to in on for with at by from is are was
were be been it its this that these those as i you he she we they my your his
her our their me him us them so if but not no yes just like get got have has
had will would can could should do does did about into over under more most
very really also than then there here when what which who whom how why all any
some no yes""".split())

_TREND_RE = re.compile(r"[a-z][a-z0-9]{2,}")


def detect_assets(text):
    """Pair codes mentioned in ``text`` (cashtags + sentiment aliases)."""
    if not text:
        return []
    found = []
    for tag, code in CASHTAGS.items():
        if re.search(r"\$" + tag + r"\b", text, re.I):
            found.append(code)
    low = text.lower()
    for code, aliases in ALIASES.items():
        if code in found:
            continue
        if any(re.search(r"\b" + re.escape(a.lower()) + r"\b", low)
               for a in aliases):
            found.append(code)
    return found


def score_social_text(text):
    """Lexicon score + social-slang overlay for one post/comment."""
    base = score_text(text or "")
    low = (text or "").lower()
    extra_raw = 0.0
    extra_mag = 0.0
    terms = list(base["terms"])
    used = []
    for rx, term, w in _SLANG_RES:
        for m in rx.finditer(low):
            s, e = m.span()
            if any(s < ue and e > us for us, ue in used):
                continue
            used.append((s, e))
            extra_raw += w
            extra_mag += abs(w)
            terms.append((term, round(w, 3)))
    score = max(-1.0, min(1.0, base["score"] + extra_raw / 2.0))
    magnitude = max(0.0, min(1.0, base["magnitude"] + extra_mag / 2.0))
    label = ("positive" if score >= 0.08 else
             ("negative" if score <= -0.08 else "neutral"))
    return {"score": round(score, 4), "label": label,
            "magnitude": round(magnitude, 4), "terms": terms,
            "kinds": base["kinds"]}


def score_social_items(items):
    """Score social items reusing the sentiment lexicon scorer.

    Each item: ``{ts, source, text, title?, author?, assets?, url?}``.
    Returns per-item ``{score, label, magnitude, asset, source, ts,
    author, text, url, terms, kinds}`` where ``asset`` is the first
    detected pair code (or the item's own first asset) or None.
    """
    out = []
    for it in items:
        text = ((it.get("title") or "") + ". " + (it.get("text") or "")
                ).strip(". ")
        r = score_social_text(text)
        assets = [a for a in (it.get("assets") or []) if a] or detect_assets(text)
        out.append({"score": r["score"], "label": r["label"],
                    "magnitude": r["magnitude"], "terms": r["terms"],
                    "kinds": r["kinds"],
                    "asset": assets[0] if assets else None,
                    "assets": assets,
                    "source": it.get("source") or "social",
                    "author": it.get("author"),
                    "ts": it.get("ts"), "text": it.get("text") or "",
                    "title": it.get("title") or "",
                    "url": it.get("url")})
    return out


def aggregate_social_sentiment(items, asset, window=3600, bar_seconds=None,
                               start=None, end=None):
    """Per-asset sentiment series + volume + trending topics.

    ``items`` are raw or scored social items. Returns ``{"asset", "series",
    "volume", "trending", "n"}`` where ``series`` is ``{bar_ts: mean
    score}``, ``volume`` is ``{bar_ts: item count}`` and ``trending`` is
    the top-10 ``[(topic, count)]`` of asset mentions / keywords in the
    window (cashtags, alias words and frequent content words).
    """
    bar = int(bar_seconds or window)
    if bar <= 0:
        raise ValueError("bar_seconds must be positive")
    scored = (list(items) if items and "score" in items[0]
              else score_social_items(items))
    # Normalise: keep items about this asset (None asset = market-wide, kept).
    want = str(asset).upper() if asset else None
    kept = []
    for it in scored:
        assets = [str(a).upper() for a in (it.get("assets") or [])]
        if it.get("asset"):
            assets.append(str(it["asset"]).upper())
        if want is None or want in assets or not assets:
            if it.get("ts") is not None:
                kept.append(it)
    if not kept:
        return {"asset": asset, "series": {}, "volume": {},
                "trending": [], "n": 0}
    lo = math.floor((start if start is not None
                     else min(float(i["ts"]) for i in kept)) / bar) * bar
    hi = math.floor((end if end is not None
                     else max(float(i["ts"]) for i in kept)) / bar) * bar
    buckets, vols = {}, {}
    for it in kept:
        b = math.floor(float(it["ts"]) / bar) * bar
        buckets.setdefault(b, []).append(float(it.get("score") or 0.0))
        vols[b] = vols.get(b, 0) + 1
    series = {b: round(sum(v) / len(v), 4) if v else 0.0
              for b, v in ((b, buckets.get(b, []))
                           for b in range(lo, hi + 1, bar))}
    volume = {b: vols.get(b, 0) for b in range(lo, hi + 1, bar)}
    # Trending topics: cashtags + alias words + frequent content words.
    counts = Counter()
    for it in kept:
        text = ((it.get("title") or "") + " " + (it.get("text") or "")).lower()
        for tag in re.findall(r"\$([a-z]{2,10})\b", text):
            counts["$" + tag] += 1
        for w in _TREND_RE.findall(text):
            if w not in _STOPWORDS and len(w) > 2:
                counts[w] += 1
    trending = counts.most_common(10)
    return {"asset": asset, "series": series, "volume": volume,
            "trending": trending, "n": len(kept)}


def detect_sentiment_shift(series, window=6, shift_threshold=0.3,
                           volume_series=None, volume_sigma=2.0):
    """Detect sudden sentiment shifts in a series.

    ``series`` is ``{bar_ts: score}`` or a list of ``(ts, score)``.
    A shift fires when the rolling mean over ``window`` bars moves by at
    least ``shift_threshold`` against the previous ``window`` bars.
    With ``volume_series`` (``{bar_ts: count}``), a bar is also flagged as
    a volume spike when its count exceeds mean + ``volume_sigma`` stddevs.
    Returns ``[{at, direction, magnitude, volume_spike}]`` sorted by time;
    ``direction`` is ``"up"`` or ``"down"``.
    """
    if isinstance(series, dict):
        pts = sorted((float(t), float(s)) for t, s in series.items())
    else:
        pts = sorted((float(r[0]), float(r[1])) for r in series)
    if len(pts) < 2 * window:
        return []
    events = []
    vols = None
    if volume_series:
        if isinstance(volume_series, dict):
            vols = [float(volume_series.get(t, 0)) for t, _ in pts]
        else:
            vols = [float(v) for _, v in volume_series]
        # Baseline over bars that actually had items: on a sparse series
        # (mostly empty bars) a mean over all bars is ~0 and a single post
        # would "spike". A spike needs >= 3 items and to clear the
        # nonzero-bar baseline by volume_sigma stddevs.
        nonzero = [v for v in vols if v > 0]
        vmean = statistics.fmean(nonzero) if nonzero else 0.0
        vstd = statistics.pstdev(nonzero) if len(nonzero) > 1 else 0.0
    scores = [s for _, s in pts]
    for i in range(2 * window - 1, len(pts)):
        prev = scores[i - 2 * window + 1: i - window + 1]
        now = scores[i - window + 1: i + 1]
        delta = statistics.fmean(now) - statistics.fmean(prev)
        v_spike = False
        if vols is not None and vstd > 0:
            v_spike = vols[i] >= 3 and vols[i] > vmean + volume_sigma * vstd
        if abs(delta) >= shift_threshold or v_spike:
            events.append({"at": pts[i][0],
                           "direction": "up" if delta >= 0 else "down",
                           "magnitude": round(delta, 4),
                           "volume_spike": bool(v_spike)})
    return events


def social_signals(sentiment_series, volume_series=None, threshold=0.2,
                   volume_confirm=False):
    """Per-bar positions from a social sentiment series: (bars, positions).

    Long (+1) when sentiment exceeds ``+threshold``, short (-1) below
    ``-threshold``, flat otherwise. With ``volume_confirm=True`` a signal
    also needs volume at or above the series median (thin chatter does not
    move a position on its own).
    """
    if isinstance(sentiment_series, dict):
        pts = sorted((float(t), float(s)) for t, s in sentiment_series.items())
    else:
        pts = sorted((float(r[0]), float(r[1])) for r in sentiment_series)
    bars = [t for t, _ in pts]
    med = None
    if volume_confirm and volume_series:
        vals = ([float(volume_series.get(t, 0)) for t in bars]
                if isinstance(volume_series, dict)
                else [float(v) for _, v in volume_series])
        med = statistics.median(vals) if vals else 0
    positions = []
    for i, (_, score) in enumerate(pts):
        if abs(score) < threshold:
            positions.append(0)
            continue
        if med is not None:
            v = (float(volume_series.get(bars[i], 0))
                 if isinstance(volume_series, dict)
                 else float(volume_series[i][1]))
            if v < med:
                positions.append(0)
                continue
        positions.append(1 if score > 0 else -1)
    return bars, positions


def generate_social_signals(ohlc, sentiment_series=None, volume_series=None,
                            threshold=0.2, volume_confirm=False, **kwargs):
    """Framework-compatible ``generate_signals(ohlc)`` for social sentiment.

    Returns ``list[int]`` (+1/-1/0) aligned to the ohlc bars. Each bar uses
    the latest sentiment at or before its close (no look-ahead); bars with
    no social data yet are flat. Mirrors
    :func:`botlib.news_strategy.generate_signals`.
    """
    if isinstance(ohlc, dict):
        ts_list = [float(t) for t in (ohlc.get("ts") or ohlc.get("timestamps")
                                      or ohlc.get("time"))]
    else:
        rows = list(ohlc)
        ts_list = [float(r["ts"]) if isinstance(r, dict) else float(r[0])
                   for r in rows]
    n = len(ts_list)
    if n == 0:
        return []
    if isinstance(sentiment_series, dict):
        pts = sorted((float(t), float(s))
                     for t, s in sentiment_series.items())
    elif sentiment_series:
        pts = sorted((float(r[0]), float(r[1])) for r in sentiment_series)
    else:
        pts = []
    if not pts:
        return [0] * n
    s_ts = [p[0] for p in pts]
    med = None
    if volume_confirm and volume_series:
        vals = ([float(volume_series.get(t, 0)) for t, _ in pts]
                if isinstance(volume_series, dict)
                else [float(v) for _, v in volume_series])
        med = statistics.median(vals) if vals else 0
    out = []
    for t in ts_list:
        i = bisect.bisect_right(s_ts, t) - 1
        if i < 0:
            out.append(0)
            continue
        score = pts[i][1]
        if abs(score) < threshold:
            out.append(0)
            continue
        if med is not None:
            v = (float(volume_series.get(pts[i][0], 0))
                 if isinstance(volume_series, dict)
                 else float(volume_series[i][1]))
            if v < med:
                out.append(0)
                continue
        out.append(1 if score > 0 else -1)
    return out


def register_social_strategies(registry):
    """Register the social strategies in the framework REGISTRY.

    Same pattern as :func:`botlib.news_strategy.register_news_strategies`:
    ``registry`` may be a plain dict or an object with a ``register(name,
    fn)`` method. Registers ``social_sentiment`` (threshold 0.2) and
    ``social_sentiment_strict`` (threshold 0.3). Returns registered names.
    Sentiment/volume series are attached by the caller via ``functools.partial``
    or keyword arguments — exactly like the news strategies.
    """
    def _make(**defaults):
        def fn(ohlc, **kw):
            merged = dict(defaults)
            merged.update(kw)
            return generate_social_signals(ohlc, **merged)
        fn.__name__ = "social_sentiment"
        return fn

    names = []
    for name, fn in (("social_sentiment", _make()),
                     ("social_sentiment_strict", _make(threshold=0.3))):
        if hasattr(registry, "register"):
            registry.register(name, fn)
        else:
            registry[name] = fn
        names.append(name)
    return names


# ------------------------------------------------------------------ fetchers
def _http_get_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                              "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise FetchError("GET %s -> HTTP %s" % (url, resp.status))
            return json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raise FetchError("GET %s -> HTTP %s" % (url, e.code))
    except urllib.error.URLError as e:
        raise FetchError("GET %s failed: %s" % (url, e.reason))


def _http_get_text(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                              "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise FetchError("GET %s -> HTTP %s" % (url, resp.status))
            return resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raise FetchError("GET %s -> HTTP %s" % (url, e.code))
    except urllib.error.URLError as e:
        raise FetchError("GET %s failed: %s" % (url, e.reason))


def _cache_path(cache_dir, key):
    d = Path(cache_dir) if cache_dir else DEFAULT_CACHE_DIR
    d.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", key)
    return d / (safe + ".json")


def _cache_read(path, max_age_s):
    try:
        row = json.loads(path.read_text())
        if time.time() - float(row["fetched_at"]) <= max_age_s:
            return row["items"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def _cache_write(path, items):
    try:
        path.write_text(json.dumps({"fetched_at": time.time(),
                                    "items": items}))
    except OSError:
        pass  # cache is best-effort; a failed write must not lose the fetch


def parse_stocktwits_payload(payload):
    """Parse a StockTwits symbol-stream payload into common item dicts.

    Raises FetchError if the shape changed (fail loudly, never guess).
    """
    if not isinstance(payload, dict) or "messages" not in payload:
        raise FetchError("StockTwits payload has no 'messages' — API shape changed")
    items = []
    for m in payload["messages"]:
        try:
            body = m["body"]
            created = m["created_at"]
        except (KeyError, TypeError):
            raise FetchError("StockTwits message missing 'body'/'created_at'")
        try:
            from datetime import datetime, timezone
            ts = datetime.fromisoformat(created.replace("Z", "+00:00")) \
                .astimezone(timezone.utc).timestamp()
        except ValueError:
            raise FetchError("StockTwits bad created_at: %r" % created)
        ent = (m.get("entities") or {}).get("sentiment") or {}
        symbols = [s.get("symbol") for s in
                   (m.get("symbols") or []) if s.get("symbol")]
        items.append({"ts": ts, "source": "stocktwits",
                      "title": "", "text": body,
                      "author": (m.get("user") or {}).get("username"),
                      "assets": [], "symbols": symbols,
                      "url": "https://stocktwits.com/%s/message/%s" % (
                          (m.get("user") or {}).get("username") or "", m.get("id") or ""),
                      "platform_sentiment": ent.get("basic"),
                      "likes": (m.get("likes") or {}).get("total", 0)})
    return items


def fetch_stocktwits(symbol="BTC.X", limit=30, cache_dir=None,
                     max_age_s=900, pause_s=DEFAULT_PAUSE_S):
    """Fetch a StockTwits symbol stream (public API, no key)."""
    key = "stocktwits_%s_%d" % (symbol, limit)
    path = _cache_path(cache_dir, key)
    cached = _cache_read(path, max_age_s)
    if cached is not None:
        return cached
    time.sleep(pause_s)
    url = ("https://api.stocktwits.com/api/2/streams/symbol/%s.json?limit=%d"
           % (symbol, limit))
    items = parse_stocktwits_payload(_http_get_json(url))
    _cache_write(path, items)
    return items


_MSG_TEXT_RE = re.compile(
    r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', re.S)
_MSG_TIME_RE = re.compile(
    r'<time datetime="([^"]+)"[^>]*>.*?</time>', re.S)
_TAG_RE = re.compile(r"<[^>]+>")


def parse_telegram_html(html_text, channel):
    """Parse a t.me/s/<channel> preview page into common item dicts.

    Raises FetchError when the page has no message markup at all — either
    the channel disabled its public preview (a per-channel gap) or
    Telegram changed the layout. The caller distinguishes by the message.
    """
    if "tgme_widget_message_text" not in html_text:
        raise FetchError(
            "Telegram @%s: no message markup — preview disabled for this "
            "channel or layout changed" % channel)
    from datetime import datetime, timezone
    texts = _MSG_TEXT_RE.findall(html_text)
    times = _MSG_TIME_RE.findall(html_text)
    if not texts:
        raise FetchError("Telegram @%s: message markup present but no "
                         "messages parsed — layout changed" % channel)
    items = []
    for i, raw in enumerate(texts):
        text = html_lib.unescape(_TAG_RE.sub(" ", raw)).strip()
        text = re.sub(r"\s+", " ", text)
        ts = None
        if i < len(times):
            try:
                ts = datetime.fromisoformat(
                    times[i].replace("Z", "+00:00")).astimezone(
                        timezone.utc).timestamp()
            except ValueError:
                ts = None
        items.append({"ts": ts or time.time(), "source": "telegram:%s" % channel,
                      "title": "", "text": text, "author": channel,
                      "assets": [], "url": "https://t.me/s/%s" % channel})
    return items


def fetch_telegram_channel(channel, limit=20, cache_dir=None,
                           max_age_s=900, pause_s=DEFAULT_PAUSE_S):
    """Fetch a public Telegram channel's preview page (t.me/s/<channel>)."""
    key = "telegram_%s_%d" % (channel, limit)
    path = _cache_path(cache_dir, key)
    cached = _cache_read(path, max_age_s)
    if cached is not None:
        return cached
    time.sleep(pause_s)
    items = parse_telegram_html(
        _http_get_text("https://t.me/s/%s" % channel), channel)[:limit]
    _cache_write(path, items)
    return items


def parse_reddit_payload(payload):
    """Parse a Reddit subreddit listing JSON payload into item dicts."""
    try:
        children = payload["data"]["children"]
    except (KeyError, TypeError):
        raise FetchError("Reddit payload has no data.children — shape changed")
    items = []
    for c in children:
        d = c.get("data") or {}
        title = d.get("title") or ""
        body = d.get("selftext") or ""
        items.append({"ts": float(d.get("created_utc") or 0),
                      "source": "reddit:%s" % (d.get("subreddit") or ""),
                      "title": title, "text": body,
                      "author": d.get("author"),
                      "assets": [],
                      "url": "https://www.reddit.com" + (d.get("permalink") or ""),
                      "score": d.get("score"), "comments": d.get("num_comments")})
    return items


class _OldRedditParser(HTMLParser):
    """Parse an old.reddit.com subreddit listing page.

    Each post is a ``<div class="thing ...">`` carrying data-*
    attributes (data-timestamp, data-score, data-author, data-subreddit,
    data-url) and a ``<p class="title"><a class="title" href="...">``
    holding the title. Depth-tracked so nested divs do not close the
    post early.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.posts = []
        self._cur = None
        self._depth = 0
        self._in_title_a = False
        self._title_buf = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        cls = d.get("class", "")
        if tag == "div" and "thing" in cls.split() and self._cur is None:
            self._cur = {"ts": d.get("data-timestamp"),
                         "score": d.get("data-score"),
                         "author": d.get("data-author"),
                         "subreddit": d.get("data-subreddit"),
                         "url": d.get("data-url"),
                         "title": "", "permalink": ""}
            self._depth = 1
        elif tag == "div" and self._cur is not None:
            self._depth += 1
        elif tag == "a" and self._cur is not None and "title" in cls.split():
            self._in_title_a = True
            self._title_buf = []
            self._cur["permalink"] = d.get("href", "")

    def handle_data(self, data):
        if self._in_title_a:
            self._title_buf.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._in_title_a:
            self._in_title_a = False
            if self._cur is not None:
                self._cur["title"] = "".join(self._title_buf).strip()
        elif tag == "div" and self._cur is not None:
            self._depth -= 1
            if self._depth <= 0:
                if self._cur.get("title"):
                    self.posts.append(self._cur)
                self._cur = None
                self._depth = 0


def parse_reddit_html(html_text, subreddit):
    """Parse an old.reddit.com subreddit listing page into item dicts
    (same shape as parse_reddit_payload, so the sentiment path is
    unchanged). HTML listings carry the title only (no post body), so
    ``text`` is empty and scoring runs on the title. Raises FetchError
    when no posts are found (blocked page, CAPTCHA, or a layout
    change) — fail loudly, never guess."""
    parser = _OldRedditParser()
    parser.feed(html_text)
    parser.close()
    if not parser.posts:
        raise FetchError(
            "Reddit HTML has no post listings — blocked page or layout changed")
    items = []
    for p in parser.posts:
        sub = p.get("subreddit") or subreddit
        href = p.get("permalink") or ""
        url = ("https://old.reddit.com" + href if href.startswith("/")
               else href or p.get("url") or "")
        try:
            ts = float(p.get("ts") or 0)
        except ValueError:
            ts = 0.0
        try:
            score = (int(p["score"]) if p.get("score") not in (None, "")
                     else None)
        except ValueError:
            score = None
        items.append({"ts": ts, "source": "reddit:%s" % sub,
                      "title": p.get("title") or "", "text": "",
                      "author": p.get("author"), "assets": [],
                      "url": url, "score": score, "comments": None})
    return items


def fetch_reddit_html(subreddit, sort="new", limit=25, cache_dir=None):
    """Scrape a subreddit listing page (old.reddit.com) via the polite
    scraper (robots.txt-checked, cached, rate-limited). No key, no
    login, public data only. Raises SourceGapError when robots.txt
    disallows the page or Reddit blocks the request (403/429) — do
    NOT fight the block; the caller falls back to the working social
    sources."""
    if _polite_get is None:
        raise SourceGapError(
            "reddit", "scraper unavailable",
            "botlib.scrapers could not be imported")
    url = ("https://old.reddit.com/r/%s/%s/?limit=%d"
           % (subreddit, sort, limit))
    res = _polite_get(url, cache_dir=cache_dir or DEFAULT_CACHE_DIR)
    if not res.get("ok"):
        raise SourceGapError(
            "reddit", "Reddit HTML scrape unavailable",
            "polite_get failed for %s: %s" % (url, res.get("error")))
    return parse_reddit_html(res["text"], subreddit)


def _fetch_reddit_json(subreddit, sort, limit):
    """One public-JSON fetch (no cache, no pause — the caller handles
    those). Raises SourceGapError on 403/429, FetchError otherwise."""
    url = ("https://www.reddit.com/r/%s/%s.json?limit=%d"
           % (subreddit, sort, limit))
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                              "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            if resp.status != 200:
                raise FetchError("GET %s -> HTTP %s" % (url, resp.status))
            payload = json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise SourceGapError(
                "reddit", "Reddit returns HTTP %d from this IP" % e.code,
                "public JSON endpoint blocked; see SOURCE_STATUS['reddit']")
        raise FetchError("GET %s -> HTTP %s" % (url, e.code))
    except urllib.error.URLError as e:
        raise FetchError("GET %s failed: %s" % (url, e.reason))
    return parse_reddit_payload(payload)


def fetch_reddit(subreddit, sort="new", limit=25, cache_dir=None,
                 max_age_s=900, pause_s=DEFAULT_PAUSE_S):
    """Fetch a subreddit listing (no key, no login, no OAuth app).

    Tries the public JSON endpoint first, then the HTML scrape of
    old.reddit.com (Adam, 2026-11-28: scrape Reddit). Both feed the
    same item shape into score_social_items / aggregate_social_sentiment.
    Currently GAP from the worker: Reddit returns 403 on JSON and HTML
    from this IP, and robots.txt disallows all crawling on www and old
    (verified 2026-11-28) — raises SourceGapError instead of fighting
    the block; works unchanged if the block lifts or the bots run from
    an unblocked IP. The social sentiment falls back to the working
    sources (StockTwits, Telegram).
    """
    key = "reddit_%s_%s_%d" % (subreddit, sort, limit)
    path = _cache_path(cache_dir, key)
    cached = _cache_read(path, max_age_s)
    if cached is not None:
        return cached
    time.sleep(pause_s)
    errors = []
    try:
        items = _fetch_reddit_json(subreddit, sort, limit)
    except (FetchError, SourceGapError) as e:
        errors.append("json: %s" % e)
        items = None
    if items is None:
        try:
            items = fetch_reddit_html(subreddit, sort, limit,
                                      cache_dir=cache_dir)
        except (FetchError, SourceGapError) as e:
            errors.append("html: %s" % e)
            items = None
    if items is None:
        raise SourceGapError(
            "reddit", "Reddit blocks automated access from this server",
            "json + html scrape both failed: %s" % "; ".join(errors))
    _cache_write(path, items)
    return items


def fetch_x(query, limit=20, **_kw):
    """X/Twitter — GAP. No usable free API; site is a login-walled JS shell.

    Raises SourceGapError without making a request: verified from the
    worker 2026-11-28 that no post text is retrievable without an account.
    """
    raise SourceGapError(
        "x_twitter", "paid API tier or a logged-in account — neither is used",
        "query %r not attempted; no free access exists" % query)


def fetch_discord(invite_or_channel, **_kw):
    """Discord — GAP. Message content needs a login or a bot token."""
    raise SourceGapError(
        "discord", "login or bot token — neither is used",
        "only invite metadata is public; %r has no readable messages"
        % invite_or_channel)


def fetch_forum_rss(url, cache_dir=None, max_age_s=3600,
                    pause_s=DEFAULT_PAUSE_S):
    """Fetch a forum/message-board RSS feed (generic; Bitcointalk RSS is
    disabled by the site, so that board is a gap — see SOURCE_STATUS)."""
    key = "forumrss_" + re.sub(r"[^A-Za-z0-9]", "_", url)[:60]
    path = _cache_path(cache_dir, key)
    cached = _cache_read(path, max_age_s)
    if cached is not None:
        return cached
    time.sleep(pause_s)
    text = _http_get_text(url)
    items = []
    for m in re.finditer(r"<item>(.*?)</item>", text, re.S):
        block = m.group(1)
        def _tag(name):
            mm = re.search(r"<%s[^>]*>(.*?)</%s>" % (name, name), block, re.S)
            return html_lib.unescape(_TAG_RE.sub(" ", mm.group(1))).strip() \
                if mm else ""
        from datetime import datetime, timezone
        from email.utils import parsedate_to_datetime
        ts = None
        raw_date = _tag("pubDate")
        if raw_date:
            try:
                ts = parsedate_to_datetime(raw_date).timestamp()
            except (ValueError, TypeError):
                ts = None
        items.append({"ts": ts or time.time(), "source": "forum-rss",
                      "title": _tag("title"), "text": _tag("description"),
                      "author": _tag("dc:creator") or None, "assets": [],
                      "url": _tag("link")})
    if not items and "<item>" not in text:
        raise FetchError("RSS feed %s returned no <item> entries — feed "
                         "disabled or layout changed" % url)
    _cache_write(path, items)
    return items


def check_source(name):
    """Return the recorded status entry for a source (never fetches)."""
    return dict(SOURCE_STATUS.get(name, {"status": "unknown",
                                         "access": "unknown",
                                         "gives": "unknown"}))


def fetch_all_social(symbols=None, channels=None, subreddits=None,
                     cache_dir=None, max_age_s=900):
    """Fetch every working social source; gaps are reported, not fatal.

    Returns ``(items, failures)`` where ``failures`` is a list of
    ``{source, error}`` dicts — including the known gaps, so a caller can
    log exactly what did not work and why.
    """
    items, failures = [], []
    for sym in (symbols or STOCKTWITS_SYMBOLS):
        try:
            items += fetch_stocktwits(sym, cache_dir=cache_dir,
                                      max_age_s=max_age_s)
        except (FetchError, SourceGapError) as e:
            failures.append({"source": "stocktwits:%s" % sym,
                             "error": str(e)})
    for ch in (channels or TELEGRAM_CHANNELS):
        try:
            items += fetch_telegram_channel(ch, cache_dir=cache_dir,
                                            max_age_s=max_age_s)
        except (FetchError, SourceGapError) as e:
            failures.append({"source": "telegram:%s" % ch, "error": str(e)})
    for sub in (subreddits or []):
        try:
            items += fetch_reddit(sub, cache_dir=cache_dir,
                                  max_age_s=max_age_s)
        except (FetchError, SourceGapError) as e:
            failures.append({"source": "reddit:%s" % sub, "error": str(e)})
    return items, failures
