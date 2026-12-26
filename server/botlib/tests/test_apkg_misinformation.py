"""Tests for botlib misinformation detection (see test_social.py header)."""

"""Package-import mirror of test_misinformation.py: same scenarios, but importing the
modules as botlib.* so coverage.py attributes the executed lines
to the botlib package the gate measures. The original file is
untouched; this file only changes the imports."""


import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from botlib.misinformation import (cross_check, detect_coordinated_campaign,
                            filter_verified_sentiment, load_flagged,
                            log_flagged, source_credibility)

BASE_TS = 1793000000


def _src(source, text, url=None, ts=BASE_TS):
    return {"source": source, "ts": ts, "text": text, "url": url or "",
            "title": ""}


def _item(ts, text, source, author, asset="XXBTZUSD", score=0.0, label=None):
    return {"ts": ts, "source": source, "text": text, "title": "",
            "author": author, "asset": asset, "assets": [asset],
            "score": score,
            "label": label or ("positive" if score > 0 else
                               ("negative" if score < 0 else "neutral"))}


class TestSourceCredibility(unittest.TestCase):
    def test_primary_highest(self):
        c = source_credibility("SEC official announcement")
        self.assertEqual(c["tier"], 1)
        self.assertGreaterEqual(c["score"], 0.85)

    def test_established_outlet(self):
        self.assertEqual(source_credibility("CoinDesk")["tier"], 2)
        self.assertEqual(source_credibility("Reuters")["tier"], 2)

    def test_aggregator_mid(self):
        self.assertEqual(source_credibility("Yahoo Finance")["tier"], 3)

    def test_anonymous_lowest(self):
        c = source_credibility("anonymous")
        self.assertEqual(c["tier"], 4)
        self.assertLess(c["score"], 0.3)

    def test_unknown_defaults_low(self):
        self.assertEqual(source_credibility("some-random-blog-xyz")["tier"], 4)

    def test_dict_item_uses_url(self):
        c = source_credibility({"source": "blog post",
                                "url": "https://www.reuters.com/markets/x"})
        self.assertEqual(c["tier"], 2)


class TestCrossCheck(unittest.TestCase):
    CLAIM = "Bitcoin ETF approved by the SEC"

    def test_three_independent_plus_primary_passes(self):
        sources = [
            _src("SEC official announcement", self.CLAIM,
                 "https://www.sec.gov/news/press-release/2026-1"),
            _src("Reuters", self.CLAIM + " — regulators clear spot funds",
                 "https://www.reuters.com/markets/bitcoin-etf"),
            _src("CoinDesk", self.CLAIM + " in a landmark decision",
                 "https://www.coindesk.com/markets/bitcoin-etf"),
        ]
        r = cross_check(self.CLAIM, sources)
        self.assertEqual(r["verdict"], "corroborated")
        self.assertEqual(r["n_independent"], 3)
        self.assertTrue(r["has_primary_source"])

    def test_one_anonymous_account_downgraded(self):
        r = cross_check(self.CLAIM, [
            _src("anonymous", self.CLAIM, "https://x.com/anon123/status/1")])
        self.assertEqual(r["verdict"], "single_source")
        self.assertEqual(r["n_independent"], 1)
        self.assertFalse(r["has_primary_source"])

    def test_syndication_counts_as_one(self):
        # Same wire text on two domains that syndicate it -> one source.
        wire = ("Bitcoin ETF approved by the SEC after months of review "
                "and public comment on the filings")
        sources = [
            _src("Yahoo Finance", wire, "https://finance.yahoo.com/news/x"),
            _src("MSN", wire, "https://www.msn.com/news/x"),
        ]
        r = cross_check(self.CLAIM, sources)
        self.assertEqual(r["n_independent"], 1)
        self.assertEqual(r["verdict"], "single_source")

    def test_no_sources_unverified(self):
        self.assertEqual(cross_check(self.CLAIM, [])["verdict"], "unverified")


class TestCampaignDetection(unittest.TestCase):
    def _spike(self, n=12, primary=False):
        items = []
        for i in range(n):
            items.append(_item(BASE_TS + i * 60,
                               "Bitcoin to the moon 100x pump buy now",
                               "stocktwits", "anon%d" % i, score=0.8))
        if primary:
            items.append(_item(BASE_TS + 30,
                               "SEC approves spot Bitcoin ETF",
                               "SEC official announcement", "sec",
                               score=0.8))
        return items

    def test_coordinated_spike_no_source_flagged(self):
        camps = detect_coordinated_campaign(self._spike())
        self.assertEqual(len(camps), 1)
        self.assertTrue(camps[0]["campaign"])
        self.assertEqual(camps[0]["asset"], "XXBTZUSD")
        self.assertEqual(camps[0]["direction"], "positive")
        self.assertEqual(camps[0]["items"], 12)
        self.assertGreater(camps[0]["confidence"], 0.5)

    def test_spike_with_primary_source_not_flagged(self):
        camps = detect_coordinated_campaign(self._spike(primary=True))
        self.assertEqual(camps, [])

    def test_organic_varied_crowd_not_flagged(self):
        items = []
        texts = ["Bitcoin surges on ETF inflows", "BTC rally continues",
                 "Ethereum upgrade lifts market mood", "Bitcoin breaks out",
                 "Strong buying across crypto majors", "BTC holds gains",
                 "Bitcoin steady after Fed comments", "Crypto market rallies",
                 "BTC momentum building into weekend", "Bitcoin up on volume"]
        for i, t in enumerate(texts):
            items.append(_item(BASE_TS + i * 60, t, "stocktwits",
                               "trader%d" % i, score=0.5))
        self.assertEqual(detect_coordinated_campaign(items), [])

    def test_small_spike_not_flagged(self):
        items = [_item(BASE_TS + i * 60, "Bitcoin pump buy now",
                       "stocktwits", "anon%d" % i, score=0.8)
                 for i in range(4)]
        self.assertEqual(detect_coordinated_campaign(items), [])


class TestFilterGate(unittest.TestCase):
    def test_drops_false_keeps_true(self):
        true_items = [
            _item(BASE_TS, "SEC approves spot Bitcoin ETF",
                  "SEC official announcement", "sec", score=0.7),
            _item(BASE_TS + 60, "Bitcoin ETF approved, inflows expected",
                  "CoinDesk", "coindesk", score=0.6),
            _item(BASE_TS + 120, "Bitcoin ETF approval lifts market",
                  "Reuters", "reuters", score=0.5),
        ]
        false_items = [
            _item(BASE_TS, "Secret insider says Bitcoin will crash to zero tonight",
                  "anonymous", "anon1", score=-0.8),
            _item(BASE_TS + 60, "Whale dumping everything, total collapse coming",
                  "anonymous", "anon2", score=-0.7),
        ]
        kept = filter_verified_sentiment(true_items + false_items)
        kept_texts = [k["text"] for k in kept]
        self.assertEqual(len(kept), 3)
        self.assertTrue(all("insider" not in t and "collapse" not in t
                            for t in kept_texts))

    def test_dropped_list_and_reasons(self):
        items = [_item(BASE_TS, "Unverified rumour coin will 100x tomorrow",
                       "anonymous", "anon1", score=0.9)]
        dropped = []
        kept = filter_verified_sentiment(items, dropped=dropped)
        self.assertEqual(kept, [])
        self.assertEqual(len(dropped), 1)
        self.assertIn("unverified", dropped[0][1])

    def test_campaign_items_dropped_by_gate(self):
        items = [_item(BASE_TS + i * 60, "Bitcoin to the moon 100x pump buy now",
                       "stocktwits", "anon%d" % i, score=0.8)
                 for i in range(12)]
        kept = filter_verified_sentiment(items)
        self.assertEqual(kept, [])


class TestFlaggedLog(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "flagged.jsonl")
            item = _item(BASE_TS, "Fake rumour text", "anonymous", "anon1",
                         score=-0.8)
            log_flagged(path, item, "single unverified source")
            log_flagged(path, item, "second flag")
            rows = load_flagged(path)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["reason"], "single unverified source")
            self.assertEqual(rows[0]["source"], "anonymous")
            self.assertIn("Fake rumour", rows[0]["text"])

    def test_missing_file_empty(self):
        self.assertEqual(load_flagged("/nonexistent/path/flagged.jsonl"), [])


if __name__ == "__main__":
    unittest.main()
