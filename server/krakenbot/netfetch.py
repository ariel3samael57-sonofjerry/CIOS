"""Light, polite HTTP fetcher for public research data (PAPER ONLY).

Free public endpoints only, no keys. Per-host minimum interval, robots.txt
check, response size cap, short timeouts, on-disk cache with TTL. Everything
returned is untrusted DATA: callers sanitize it and never act on its text.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html import unescape
from pathlib import Path

UA = "CIOS-krakenbot-research/1.0 (paper-only research; low rate; contact via GitHub ariel3samael57-sonofjerry)"
MAX_BYTES = 600_000
TIMEOUT = 15
MIN_INTERVAL = float(os.environ.get("KRAKEN_FETCH_MIN_INTERVAL", "3"))


def cache_dir() -> Path:
    d = Path(os.environ.get("KRAKEN_INTEL_DIR", Path.home() / "cios" / "state" / "kraken-intel")) / "cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


class Fetcher:
    def __init__(self, max_requests=40, opener=None, now=time.time, sleep=time.sleep):
        self.max_requests = max_requests
        self.count = 0
        self.last_hit = {}
        self.robots = {}
        self.opener = opener or self._urlopen
        self.now, self.sleep = now, sleep
        self.log = []

    @staticmethod
    def _urlopen(url, headers, max_bytes=MAX_BYTES):
        for _ in range(3):  # urllib on 3.9 does not follow 308; follow https redirects ourselves
            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                    return r.status, r.read(max_bytes + 1)
            except urllib.error.HTTPError as e:
                loc = e.headers.get("Location") if e.code in (301, 302, 307, 308) else None
                if not loc:
                    raise
                url = urllib.parse.urljoin(url, loc)
                if not url.startswith("https://"):
                    raise
        raise urllib.error.URLError("too many redirects")

    def _wait(self, host):
        last = self.last_hit.get(host)
        if last is not None:
            gap = self.now() - last
            if gap < MIN_INTERVAL:
                self.sleep(MIN_INTERVAL - gap)
        self.last_hit[host] = self.now()

    def allowed(self, url):
        u = urllib.parse.urlparse(url)
        if u.scheme != "https":
            return False
        host = u.netloc
        if host not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                self._wait(host)
                self.count += 1
                st, body = self.opener(f"https://{host}/robots.txt", {"User-Agent": UA})
                rp.parse(body[:200_000].decode("utf-8", "replace").splitlines())
            except urllib.error.HTTPError as e:
                # RFC 9309: 4xx = no robots rules; 5xx = treat as full disallow
                rp.parse([] if 400 <= e.code < 500 else ["User-agent: *", "Disallow: /"])
            except Exception:
                rp.parse([])  # unreachable robots.txt: treat as no rules, request may still fail
            self.robots[host] = rp
        return self.robots[host].can_fetch(UA, url)

    def get(self, url, ttl=3 * 3600, accept="*/*", max_bytes=MAX_BYTES):
        """Return bytes (cached up to ttl) or None. Never raises."""
        key = hashlib.sha1(url.encode()).hexdigest()
        cp = cache_dir() / key
        try:
            if cp.exists() and self.now() - cp.stat().st_mtime < ttl:
                return cp.read_bytes()
        except OSError:
            pass
        if self.count >= self.max_requests:
            self.log.append(("budget", url))
            return None
        try:
            if not self.allowed(url):
                self.log.append(("robots_disallow", url))
                return None
            self._wait(urllib.parse.urlparse(url).netloc)
            self.count += 1
            max_bytes = min(int(max_bytes), 2_000_000)
            if max_bytes == MAX_BYTES:
                st, body = self.opener(url, {"User-Agent": UA, "Accept": accept})
            else:
                st, body = self.opener(url, {"User-Agent": UA, "Accept": accept}, max_bytes)
            if len(body) > max_bytes:
                self.log.append(("too_large", url))
                return None
            tmp = cp.with_suffix(".tmp")
            tmp.write_bytes(body)
            tmp.replace(cp)
            self.log.append(("ok", url))
            return body
        except Exception as e:  # network errors are normal; fall back to stale cache
            self.log.append((type(e).__name__, url))
            try:
                return cp.read_bytes() if cp.exists() else None
            except OSError:
                return None

    def json(self, url, ttl=3 * 3600, max_bytes=MAX_BYTES):
        b = self.get(url, ttl=ttl, accept="application/json", max_bytes=max_bytes)
        try:
            return json.loads(b.decode("utf-8", "replace")) if b else None
        except Exception:
            return None


TAG = re.compile(r"<[^>]{0,2000}>")
CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")
URLRE = re.compile(r"https?://\S+")


def clean_text(s, limit=300):
    """Strip markup, control/bidi characters and URLs; collapse space; cap length.
    The result is inert text used only for keyword scoring."""
    s = unescape(TAG.sub(" ", str(s or "")))
    s = CTRL.sub(" ", s)
    s = URLRE.sub(" ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit]


def parse_feed(body, limit=40):
    """Minimal RSS/Atom item parser (title, summary, published). No XML entities expansion."""
    if not body:
        return []
    txt = body[:MAX_BYTES].decode("utf-8", "replace")
    if "<!ENTITY" in txt:  # refuse entity tricks outright
        return []
    items = []
    for m in re.finditer(r"<(item|entry)\b.*?</\1>", txt, re.S | re.I):
        blk = m.group(0)

        def tag(*names):
            for n in names:
                mm = re.search(rf"<{n}\b[^>]*>(.*?)</{n}>", blk, re.S | re.I)
                if mm:
                    return re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", mm.group(1), flags=re.S)
            return ""
        items.append({"title": clean_text(tag("title"), 200),
                      "summary": clean_text(tag("description", "summary", "content"), 300),
                      "published": clean_text(tag("pubDate", "published", "updated"), 40)})
        if len(items) >= limit:
            break
    return items
