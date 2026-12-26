"""Tests for botlib social sentiment + misinformation modules.

Stdlib unittest only. Run from /root/cios/botlib as:
    python3 tests/test_social.py
    python3 tests/test_misinformation.py
No network is used: fetchers are tested through their parsers with
fixed fixtures, and the gap fetchers (X, Discord) through their errors.
"""

"""Package-import mirror of test_social.py: same scenarios, but importing the
modules as botlib.* so coverage.py attributes the executed lines
to the botlib package the gate measures. The original file is
untouched; this file only changes the imports."""


import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from botlib.social import (SourceGapError, aggregate_social_sentiment,
                    detect_sentiment_shift, fetch_discord, fetch_reddit,
                    fetch_reddit_html, fetch_x,
                    generate_social_signals, parse_reddit_html,
                    parse_reddit_payload,
                    parse_stocktwits_payload, parse_telegram_html,
                    register_social_strategies, score_social_items,
                    social_signals)
from botlib import social
CANNED_OLD_REDDIT_HTML = '<html><body>\n<div id="siteTable" class="sitetable linklisting">\n<div class="thing id-t3_abc123 link " data-timestamp="1795882000" data-score="123" data-author="someone" data-subreddit="CryptoCurrency" data-url="/r/CryptoCurrency/comments/abc123/bitcoin_surges/">\n  <p class="parent"></p>\n  <span class="rank">1</span>\n  <div class="midcol unvoted"><div class="arrow up"></div><div class="score">123</div></div>\n  <div class="entry unvoted">\n    <p class="title"><a class="title may-blank" href="/r/CryptoCurrency/comments/abc123/bitcoin_surges/">Bitcoin surges past $60k</a></p>\n    <p class="tagline">submitted by <a href="/user/someone">someone</a></p>\n  </div>\n</div>\n<div class="thing id-t3_def456 link " data-timestamp="1795881900" data-score="45" data-author="other" data-subreddit="CryptoCurrency" data-url="/r/CryptoCurrency/comments/def456/ethereum_upgrade/">\n  <div class="midcol unvoted"><div class="arrow up"></div></div>\n  <div class="entry unvoted">\n    <p class="title"><a class="title may-blank" href="/r/CryptoCurrency/comments/def456/ethereum_upgrade/">Ethereum upgrade goes live</a></p>\n  </div>\n</div>\n</div>\n</body></html>'


from botlib.misinformation import (cross_check, detect_coordinated_campaign,
                            filter_verified_sentiment, load_flagged,
                            log_flagged, source_credibility)

BASE_TS = 1793000000  # fixed epoch for synthetic series


def _item(ts, text, source="stocktwits", author="user1", asset="XXBTZUSD",
          score=None):
    d = {"ts": ts, "source": source, "text": text, "title": "",
         "author": author, "asset": asset,
         "assets": [asset] if asset else []}
    if score is not None:
        d["score"] = score
    return d


class TestSocialScorer(unittest.TestCase):
    def test_bullish_slang(self):
        r = score_social_items([_item(BASE_TS, "Bitcoin to the moon! hodl diamond hands, wagmi")])
        self.assertGreater(r[0]["score"], 0.2)
        self.assertEqual(r[0]["label"], "positive")
        self.assertEqual(r[0]["asset"], "XXBTZUSD")

    def test_bearish_slang(self):
        r = score_social_items([_item(BASE_TS, "Totally rekt, dumping everything, pure fud everywhere")])
        self.assertLess(r[0]["score"], -0.2)
        self.assertEqual(r[0]["label"], "negative")

    def test_neutral(self):
        r = score_social_items([_item(BASE_TS, "Bitcoin trades near $90,000 as traders await the weekend")])
        self.assertEqual(r[0]["label"], "neutral")
        self.assertAlmostEqual(r[0]["score"], 0.0, places=1)

    def test_cashtag_detected(self):
        r = score_social_items([_item(BASE_TS, "$SOL surges to record high, inflows strong", asset=None)])
        self.assertEqual(r[0]["asset"], "SOLUSD")
        self.assertGreater(r[0]["score"], 0.2)

    def test_bullish_news_lexicon_reused(self):
        # A plain news-style headline still scores via the shared lexicon.
        r = score_social_items([_item(BASE_TS, "Bitcoin surges to record high as ETF inflows accelerate")])
        self.assertGreater(r[0]["score"], 0.2)


class TestAggregate(unittest.TestCase):
    def test_series_volume_trending(self):
        base = BASE_TS // 3600 * 3600  # hour-aligned so bars are exact
        items = []
        for i in range(6):
            items.append(_item(base + i * 600,
                               "Bitcoin surges, moon, bullish inflows",
                               author="u%d" % i))
        for i in range(2):
            items.append(_item(base + 3600 + i * 600,
                               "Bitcoin crashes, rekt, dumping",
                               author="v%d" % i))
        agg = aggregate_social_sentiment(items, "XXBTZUSD", window=3600)
        self.assertEqual(agg["n"], 8)
        self.assertEqual(len(agg["series"]), 2)
        self.assertGreater(list(agg["series"].values())[0], 0)
        self.assertLess(list(agg["series"].values())[1], 0)
        self.assertEqual(agg["volume"][base], 6)
        topics = dict(agg["trending"])
        self.assertIn("bitcoin", topics)

    def test_empty(self):
        agg = aggregate_social_sentiment([], "XXBTZUSD")
        self.assertEqual(agg["series"], {})
        self.assertEqual(agg["n"], 0)


class TestShiftDetection(unittest.TestCase):
    def test_known_shift_fires_at_right_bar(self):
        # 12 flat bars at +0.1, then 6 bars at -0.6: the shift must fire
        # once the new regime fills the rolling window, not before.
        series = {}
        for i in range(12):
            series[BASE_TS + i * 3600] = 0.1
        for i in range(12, 18):
            series[BASE_TS + i * 3600] = -0.6
        events = detect_sentiment_shift(series, window=3, shift_threshold=0.3)
        self.assertTrue(events)
        # First event: rolling mean over bars 11-13 vs 8-10 -> delta -0.47.
        first = events[0]["at"]
        self.assertEqual(first, BASE_TS + 13 * 3600)
        self.assertEqual(events[0]["direction"], "down")
        self.assertLess(events[0]["magnitude"], -0.3)
        # No event in the flat regime.
        self.assertTrue(all(e["at"] >= BASE_TS + 12 * 3600 for e in events))

    def test_no_shift_in_flat_series(self):
        series = {BASE_TS + i * 3600: 0.1 for i in range(12)}
        self.assertEqual(detect_sentiment_shift(series, window=3), [])

    def test_volume_spike(self):
        series = {BASE_TS + i * 3600: 0.1 for i in range(12)}
        vol = {BASE_TS + i * 3600: 5 for i in range(12)}
        vol[BASE_TS + 11 * 3600] = 100
        events = detect_sentiment_shift(series, window=3, volume_series=vol,
                                        volume_sigma=2.0)
        self.assertEqual(len(events), 1)
        self.assertTrue(events[0]["volume_spike"])
        self.assertEqual(events[0]["at"], BASE_TS + 11 * 3600)


class TestSocialSignals(unittest.TestCase):
    def test_direction(self):
        series = {BASE_TS + i * 3600: s for i, s in
                  enumerate([0.5, -0.5, 0.0, 0.4, -0.4])}
        bars, pos = social_signals(series, threshold=0.2)
        self.assertEqual(pos, [1, -1, 0, 1, -1])

    def test_generate_signals_no_lookahead(self):
        ohlc = {"ts": [BASE_TS + i * 3600 for i in range(5)],
                "close": [100.0] * 5}
        series = {BASE_TS + 2 * 3600: 0.5}
        sig = generate_social_signals(ohlc, sentiment_series=series)
        self.assertEqual(sig, [0, 0, 1, 1, 1])

    def test_register(self):
        reg = {}
        names = register_social_strategies(reg)
        self.assertEqual(names, ["social_sentiment", "social_sentiment_strict"])
        self.assertIn("social_sentiment", reg)
        ohlc = {"ts": [BASE_TS], "close": [100.0]}
        self.assertEqual(reg["social_sentiment"](ohlc), [0])


class TestParsers(unittest.TestCase):
    def test_stocktwits_parser(self):
        payload = {"messages": [
            {"id": 1, "body": "$BTC.X surging today",
             "created_at": "2026-11-28T10:00:00Z",
             "user": {"username": "trader1"},
             "entities": {"sentiment": {"basic": "Bullish"}},
             "symbols": [{"symbol": "BTC.X"}], "likes": {"total": 3}}]}
        items = parse_stocktwits_payload(payload)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["source"], "stocktwits")
        self.assertEqual(items[0]["author"], "trader1")
        self.assertEqual(items[0]["platform_sentiment"], "Bullish")
        self.assertAlmostEqual(items[0]["ts"], 1795860000.0, delta=2)

    def test_stocktwits_parser_shape_change_fails_loudly(self):
        with self.assertRaises(Exception):
            parse_stocktwits_payload({"not_messages": []})

    def test_telegram_parser(self):
        html_doc = ('<div class="tgme_widget_message_wrap">'
                    '<div class="tgme_widget_message_text js-message_text" dir="auto">'
                    'Bitcoin whale moves $100M to exchange</div>'
                    '<time datetime="2026-11-28T10:00:00+00:00"></time></div>')
        items = parse_telegram_html(html_doc, "cointelegraph")
        self.assertEqual(len(items), 1)
        self.assertIn("whale", items[0]["text"])
        self.assertEqual(items[0]["source"], "telegram:cointelegraph")

    def test_telegram_parser_no_markup_fails_loudly(self):
        with self.assertRaises(Exception):
            parse_telegram_html("<html><body>join this channel</body></html>",
                                "CoinDesk")

    def test_reddit_parser(self):
        payload = {"data": {"children": [
            {"data": {"title": "Bitcoin surges", "selftext": "",
                      "author": "someone", "subreddit": "Bitcoin",
                      "created_utc": 1793085600, "score": 42,
                      "num_comments": 7,
                      "permalink": "/r/Bitcoin/comments/x"}}]}}
        items = parse_reddit_payload(payload)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["source"], "reddit:Bitcoin")

    def test_gap_fetchers(self):
        with self.assertRaises(SourceGapError):
            fetch_x("bitcoin")
        with self.assertRaises(SourceGapError):
            fetch_discord("bitcoin")

    def test_reddit_html_parser(self):
        items = parse_reddit_html(CANNED_OLD_REDDIT_HTML, "CryptoCurrency")
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["source"], "reddit:CryptoCurrency")
        self.assertEqual(items[0]["title"], "Bitcoin surges past $60k")
        self.assertEqual(items[0]["ts"], 1795882000.0)
        self.assertEqual(items[0]["score"], 123)
        self.assertEqual(items[0]["author"], "someone")
        self.assertTrue(items[0]["url"].endswith(
            "/r/CryptoCurrency/comments/abc123/bitcoin_surges/"))
        self.assertEqual(items[0]["text"], "")  # HTML has title only
        self.assertEqual(items[1]["title"], "Ethereum upgrade goes live")
        self.assertEqual(items[1]["score"], 45)

    def test_reddit_html_no_posts_fails_loudly(self):
        # A blocked page / CAPTCHA / layout change: no .thing listings.
        with self.assertRaises(Exception):
            parse_reddit_html(
                "<html><head><title>Blocked</title></head>"
                "<body><h1>Blocked</h1></body></html>",
                "CryptoCurrency")
        with self.assertRaises(Exception):
            parse_reddit_html("<html><body></body></html>", "Bitcoin")

    def test_reddit_html_scrape_robots_refusal(self):
        # polite_get refuses a robots-disallowed URL: the scraper must
        # fail loudly as a gap, never fetch anyway.
        orig = social._polite_get
        social._polite_get = lambda *a, **k: {
            "ok": False,
            "error": "robots.txt disallows fetching "
                     "https://old.reddit.com/r/CryptoCurrency/new/?limit=25",
            "from_cache": False}
        try:
            with self.assertRaises(SourceGapError):
                fetch_reddit_html("CryptoCurrency")
        finally:
            social._polite_get = orig

    def test_reddit_fetch_both_paths_fail_is_a_gap(self):
        # JSON blocked AND HTML blocked -> SourceGapError (fail loudly,
        # fall back to the working social sources upstream).
        orig_json = social._fetch_reddit_json
        orig_html = social.fetch_reddit_html
        social._fetch_reddit_json = lambda *a, **k: (_ for _ in ()).throw(
            SourceGapError("reddit", "x", "json 403"))
        social.fetch_reddit_html = lambda *a, **k: (_ for _ in ()).throw(
            SourceGapError("reddit", "x", "html 403"))
        try:
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(SourceGapError):
                    fetch_reddit("CryptoCurrency", cache_dir=tmp, pause_s=0)
        finally:
            social._fetch_reddit_json = orig_json
            social.fetch_reddit_html = orig_html

    def test_reddit_html_items_feed_sentiment(self):
        # Title-only HTML items score on their title, like the JSON path.
        items = parse_reddit_html(CANNED_OLD_REDDIT_HTML, "CryptoCurrency")
        scored = score_social_items(items)
        self.assertEqual(len(scored), 2)
        self.assertEqual(scored[0]["source"], "reddit:CryptoCurrency")


if __name__ == "__main__":
    unittest.main()
