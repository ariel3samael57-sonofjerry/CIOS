"""Polite public-website scrapers for the CIOS paper-trading bots.

Scraping is the FALLBACK, not the first choice: prefer a free/no-account
API wherever one exists (see botlib/datasources.py). A scraper is built
only when (a) there is no free/no-account API, (b) the data is public
(no login, no paywall, no auth wall), and (c) the page was verified from
the server to return the data in its HTML.

Guardrails (Adam, 2026-11-28):
  * Only PUBLIC data. Anything behind a login/paywall is a gap, not scraped.
  * Respect robots.txt (checked with our honest User-Agent before fetching).
    If robots.txt disallows the page, the fetch is refused and logged.
  * Honest identification: every request carries the CIOS-paper-bot UA.
  * Polite rate: minimum delay between requests to the same host, and an
    on-disk cache with TTL so the same page is not re-fetched constantly.
    The bots poll on a daily schedule; scrapers fit that schedule.
  * If a site actively blocks automated access (bot detection, CAPTCHA,
    hard blocks), do NOT fight or bypass it -- record it as a gap and move on.
  * Fail LOUDLY: if a page's layout changed and the expected markers are
    missing, the scraper returns {"ok": False, "error": ...} -- never silent
    wrong data. The bots must never trade on garbage.

Pure stdlib. No credentials are ever sent.
"""

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

USER_AGENT = "CIOS-paper-bot/1.0 (CIOS paper-trading research bot; public data only, once daily)"
MIN_DELAY_SECONDS = 5.0
CACHE_TTL_SECONDS = 86400  # 24h default; scrapers are daily by design
DEFAULT_CACHE_DIR = "/tmp/cios-scrape-cache"

_LAST_FETCH = {}   # host -> monotonic time of last request
_ROBOTS_CACHE = {}  # robots.txt URL -> (fetched_at, disallow-prefixes or None)


def _enforce_delay(host, min_delay=MIN_DELAY_SECONDS):
    now = time.monotonic()
    last = _LAST_FETCH.get(host)
    if last is not None:
        wait = min_delay - (now - last)
        if wait > 0:
            time.sleep(wait)
    _LAST_FETCH[host] = time.monotonic()


def _parse_robots(text, agent):
    """Parse robots.txt text; return disallowed path prefixes for `agent`.

    Matches the group for `agent` if present, else the `*` group; a group
    with no Disallow lines allows everything. A bare `Disallow:` (empty)
    allows everything for that group.
    """
    groups = []  # [(agents, [disallow, ...]), ...]
    agents, disallows = None, None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if agents is not None:
                groups.append((agents, disallows))
            agents, disallows = [value.lower()], []
        elif key == "disallow" and agents is not None:
            if value:
                disallows.append(value)
    if agents is not None:
        groups.append((agents, disallows))
    agent = agent.lower()
    for agents, disallows in groups:
        if agent in agents:
            return disallows
    for agents, disallows in groups:
        if "*" in agents:
            return disallows
    return []


def robots_allowed(url, user_agent=USER_AGENT):
    """True if robots.txt allows our UA to fetch `url`.

    Fetches robots.txt with the honest UA (not Python's default UA, which
    some sites block outright -- that block is about the UA string, not the
    rules). A missing/unreachable robots.txt is treated as allowed, which
    is the standard crawler convention. Result cached for 1h.
    """
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return True  # non-web schemes (e.g. file:// in tests) have no robots
    robots_url = "%s://%s/robots.txt" % (parsed.scheme, parsed.netloc)
    now = time.monotonic()
    cached = _ROBOTS_CACHE.get(robots_url)
    if cached and now - cached[0] < 3600:
        disallows = cached[1]
    else:
        req = urllib.request.Request(robots_url, headers={"User-Agent": user_agent})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                text = resp.read().decode("utf-8", "ignore")
            disallows = _parse_robots(text, user_agent)
        except urllib.error.HTTPError as exc:
            disallows = [] if exc.code == 404 else None
        except Exception:
            disallows = None
        _ROBOTS_CACHE[robots_url] = (now, disallows)
    if disallows is None:
        return True  # robots.txt unreachable: standard convention is allow
    path = parsed.path or "/"
    return not any(path.startswith(prefix) for prefix in disallows)


def _cache_path(cache_dir, url):
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return os.path.join(cache_dir, key + ".json")


def _cache_read(cache_dir, url, ttl_seconds):
    try:
        with open(_cache_path(cache_dir, url), "r", encoding="utf-8") as fh:
            entry = json.load(fh)
        if entry.get("url") != url:
            return None
        if time.time() - entry.get("fetched_at", 0) > ttl_seconds:
            return None
        return entry.get("text")
    except Exception:
        return None


def _cache_write(cache_dir, url, text):
    try:
        os.makedirs(cache_dir, exist_ok=True)
        with open(_cache_path(cache_dir, url), "w", encoding="utf-8") as fh:
            json.dump({"url": url, "fetched_at": time.time(), "text": text}, fh)
    except Exception:
        pass  # cache failure must never break the fetch


def polite_get(url, cache_dir=DEFAULT_CACHE_DIR, ttl_seconds=CACHE_TTL_SECONDS,
               min_delay=MIN_DELAY_SECONDS, timeout=20):
    """Polite fetch: robots check -> cache -> rate-limited GET.

    Returns {"ok": True, "text": ..., "from_cache": bool} or
    {"ok": False, "error": ...}. Never raises.
    """
    cached = _cache_read(cache_dir, url, ttl_seconds)
    if cached is not None:
        return {"ok": True, "text": cached, "from_cache": True}
    if not robots_allowed(url):
        return {"ok": False, "error": "robots.txt disallows fetching %s" % url,
                "from_cache": False}
    host = urllib.parse.urlparse(url).hostname or ""
    _enforce_delay(host, min_delay)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as exc:
        return {"ok": False, "error": "HTTP %s fetching %s" % (exc.code, url),
                "from_cache": False}
    except Exception as exc:
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc),
                "from_cache": False}
    _cache_write(cache_dir, url, text)
    return {"ok": True, "text": text, "from_cache": False}


# ---------------------------------------------------------------------------
# Farside ETF flows (https://farside.co.uk/btc/ and /eth/)
# No API exists. Public HTML table, no login/paywall. robots.txt restricts
# only Twitterbot (empty Disallow) -- our UA is allowed (verified 2026-11-28).
# Poll: once daily. Values are $m net flow; (123.4) means -123.4.
# ---------------------------------------------------------------------------

FARSIDE_URLS = {
    "btc": "https://farside.co.uk/btc/",
    "eth": "https://farside.co.uk/eth/",
}
FARSIDE_MARKERS = {"btc": "IBIT", "eth": "ETHA"}
FARSIDE_POLL_INTERVAL_SECONDS = 86400

_DATE_RE = re.compile(r"^\d{2} [A-Z][a-z]{2} \d{4}$")


class _TableParser(HTMLParser):
    """Collect all tables as lists of rows of plain cell text."""

    def __init__(self):
        super().__init__()
        self.tables = []
        self._table = None
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._table = []
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            text = "".join(self._cell).replace("\xa0", " ").strip()
            self._row.append(text)
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            self.tables.append(self._table)
            self._table = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def _parse_flow_value(raw):
    """'(213.2)' -> -213.2, '0.0' -> 0.0, ''/'-' -> None."""
    raw = (raw or "").strip()
    if raw in ("", "-", "--"):
        return None
    negative = raw.startswith("(") and raw.endswith(")")
    raw = raw.strip("()").replace(",", "")
    try:
        value = float(raw)
    except ValueError:
        return None
    return -value if negative else value


def parse_farside_etf(html, asset="btc"):
    """Parse a Farside ETF page into flows.

    Returns {"ok": True, "asset", "funds", "latest", "rows"} or
    {"ok": False, "error": ...} when the expected markers are missing
    (layout changed -- fail loudly, never guess).
    """
    marker = FARSIDE_MARKERS.get(asset)
    if marker is None:
        return {"ok": False, "error": "unknown Farside asset %r (want btc/eth)" % asset}
    parser = _TableParser()
    try:
        parser.feed(html)
    except Exception as exc:
        return {"ok": False, "error": "Farside HTML parse failed: %s" % exc}
    target = None
    for table in parser.tables:
        for row in table:
            if marker in row:
                target = table
                break
        if target is not None:
            break
    if target is None:
        return {"ok": False,
                "error": "Farside layout changed: no table with %r header found" % marker}
    header = None
    for row in target:
        if marker in row:
            header = row
            break
    # Real layout (verified 2026-11-28): a top label row ends in "Total",
    # the ticker row ends in an empty cell, dated rows end in the total.
    # The "Total" label is NOT in the ticker row -- check the label row.
    has_total_label = any(
        len(row) > 0 and row[-1].strip().lower() == "total" for row in target)
    if header is None or len(header) < 3 or not has_total_label:
        return {"ok": False,
                "error": "Farside layout changed: no ticker header with %r "
                         "and Total label column: header=%r" % (marker, header)}
    funds = [cell for cell in header[1:-1] if cell]
    rows = []
    for row in target:
        if not row or not _DATE_RE.match(row[0].strip()):
            continue
        if len(row) < len(header):
            continue
        values = [_parse_flow_value(cell) for cell in row[1:1 + len(funds)]]
        total = _parse_flow_value(row[1 + len(funds)])
        rows.append({
            "date": row[0].strip(),
            "flows_usd_m": dict(zip(funds, values)),
            "total_usd_m": total,
        })
    if not rows:
        return {"ok": False,
                "error": "Farside layout changed: table has header but no dated rows"}
    return {"ok": True, "asset": asset, "funds": funds,
            "latest": rows[-1], "rows": rows}


def scrape_farside_etf_flows(asset="btc", cache_dir=DEFAULT_CACHE_DIR,
                             ttl_seconds=CACHE_TTL_SECONDS):
    """Daily US spot ETF net flows from Farside (public HTML table).

    Returns {"ok": True, "source": "farside-etf", "access_method": "scraped",
    "url", "poll_interval_seconds": 86400, "data": {...}} or
    {"ok": False, "source": "farside-etf", "error": ...}. Never raises.
    """
    url = FARSIDE_URLS.get(asset)
    if url is None:
        return {"ok": False, "source": "farside-etf",
                "error": "unknown asset %r (want btc/eth)" % asset}
    try:
        fetched = polite_get(url, cache_dir=cache_dir, ttl_seconds=ttl_seconds)
    except Exception as exc:
        return {"ok": False, "source": "farside-etf", "error": str(exc)}
    if not fetched.get("ok"):
        return {"ok": False, "source": "farside-etf",
                "error": fetched.get("error", "fetch failed")}
    parsed = parse_farside_etf(fetched["text"], asset)
    if not parsed.get("ok"):
        return {"ok": False, "source": "farside-etf", "error": parsed["error"]}
    return {
        "ok": True,
        "source": "farside-etf",
        "access_method": "scraped",
        "url": url,
        "poll_interval_seconds": FARSIDE_POLL_INTERVAL_SECONDS,
        "from_cache": fetched.get("from_cache", False),
        "data": parsed,
    }
