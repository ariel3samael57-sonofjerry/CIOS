"""Tests for botlib/datasources.py and botlib/scrapers.py.

Stdlib unittest only. Runnable as `python3 tests/test_datasources.py`
from /root/cios/botlib. Live fetcher calls are NOT required: parsing is
tested on small canned samples and graceful failure on unreachable hosts.
"""

"""Package-import mirror of test_datasources.py: same scenarios, but importing the
modules as botlib.* so coverage.py attributes the executed lines
to the botlib package the gate measures. The original file is
untouched; this file only changes the imports."""



import json
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from botlib import datasources, keyed_datasources, scrapers

# --- canned samples (hand-written, not live calls) -------------------------

CANNED_COINGECKO = {"bitcoin": {"usd": 59247, "usd_24h_change": -1.2},
                    "ethereum": {"usd": 1980.5, "usd_24h_change": 0.4}}

CANNED_CMC = {"data": [{"id": 1, "name": "Bitcoin", "symbol": "BTC",
                        "quote": {"USD": {"price": 59247.0, "market_cap": 1.19e12,
                                          "volume_24h": 3.0e10,
                                          "percent_change_24h": -2.1}}}]}

CANNED_FEAR_GREED = {"data": [{"value": "10", "value_classification": "Extreme Fear",
                              "timestamp": "1795824000"},
                             {"value": "12", "value_classification": "Extreme Fear",
                              "timestamp": "1795737600"}]}

CANNED_YAHOO = {"chart": {"result": [{"meta": {"symbol": "^GSPC", "currency": "USD"},
                                      "timestamp": [1795600000, 1795686400],
                                      "indicators": {"quote": [{"close": [6790.0, 6800.1]}]}}],
                          "error": None}}

CANNED_FRED_CSV = ("observation_date,CPIAUCSL\n"
                   "2025-10-01,324.5\n"
                   "2025-11-01,325.1\n")

CANNED_WORLDBANK = [{"page": 1},
                    [{"country": {"value": "United States"}, "date": "2024",
                      "value": 29157502000000,
                      "indicator": {"value": "GDP (current US$)"}}]]

CANNED_STABLECOINS = {"peggedAssets": [
    {"name": "Tether", "symbol": "USDT", "circulating": {"peggedUSD": 173512451035.0}},
    {"name": "USDC", "symbol": "USDC", "circulating": {"peggedUSD": 70000000000.0}}]}

CANNED_OKX_FUNDING = {"code": "0", "data": [
    {"fundingRate": "0.00005965", "fundingTime": "1795881600000",
     "instId": "BTC-USDT-SWAP"}]}

CANNED_OKX_OI = {"code": "0", "data": [
    {"instId": "BTC-USDT-SWAP", "oi": "3248849.25", "oiUsd": "1924680023.8",
     "ts": "1795876135152"}]}

CANNED_DERIBIT = {"jsonrpc": "2.0", "result": [
    {"instrument_name": "BTC-29JAN27", "mark_price": 59632.57,
     "open_interest": 36334410.0, "bid_price": 59630.0, "ask_price": 59632.5,
     "last": 59622.5}]}

CANNED_KRAKEN = {"error": [], "result": {"XXBTZUSD": {
    "a": ["59224.10", "1", "1.000"], "b": ["59224.00", "2", "2.000"],
    "c": ["59224.00", "0.00147"], "v": ["1743.1", "5271.4"],
    "p": ["59552.78", "59736.37"]}}}

CANNED_COINBASE = {"data": {"amount": "59230.195", "base": "BTC", "currency": "USD"}}

# Mirrors the real Farside layout (verified 2026-11-28): a top label row
# ending in "Total", then the ticker row (trailing cell empty), a Fee row,
# dated rows (date + per-fund values + total), and a cumulative Total row.
CANNED_FARSIDE_HTML = """<html><body><table>
<tr><th></th><th></th><th></th><th>Total</th></tr>
<tr><th></th><th>IBIT</th><th>FBTC</th><th></th></tr>
<tr><td>Fee</td><td>0.25%</td><td>0.25%</td><td></td></tr>
<tr><td>09 Nov 2026</td><td>(213.2)</td><td>0.0</td><td>(223.1)</td></tr>
<tr><td>10 Nov 2026</td><td>45.6</td><td>(36.8)</td><td>8.8</td></tr>
<tr><td>Total</td><td>61,484</td><td>9,907</td><td>51,268</td></tr>
</table></body></html>"""

BAD_HOST = "http://127.0.0.1:9/"  # unroutable loopback port: always refused


class TestCatalog(unittest.TestCase):
    def test_every_entry_has_all_required_fields(self):
        self.assertTrue(datasources.SOURCES)
        for name, entry in datasources.SOURCES.items():
            for field in datasources._REQUIRED_FIELDS:
                self.assertIn(field, entry, "%s missing %s" % (name, field))
            self.assertIn(entry["category"], datasources._CATEGORIES, name)
            self.assertIn(entry["access"], datasources._ACCESSES, name)
            self.assertIn(entry["access_method"], datasources._METHODS, name)
            self.assertIn(entry["status"], datasources._STATUSES, name)
            self.assertIsInstance(entry["needs_key"], bool, name)
            self.assertIsInstance(entry["needs_adam_approval"], bool, name)

    def test_access_and_key_fields_are_consistent(self):
        for name, entry in datasources.SOURCES.items():
            if entry["access"] == "free-account":
                self.assertTrue(entry["needs_key"], name)
                self.assertTrue(entry["needs_adam_approval"], name)
                self.assertTrue(entry["signup_notes"], name)
            if entry["access"] == "no-account":
                self.assertFalse(entry["needs_key"], name)
                self.assertFalse(entry["needs_adam_approval"], name)
            if entry["access"] == "paid":
                self.assertTrue(entry["cost"], name)
            if entry["status"] == "integrated":
                self.assertIn(entry["access_method"], ("api", "scraped"), name)

    def test_integrated_entries_have_a_fetcher(self):
        for name, entry in datasources.SOURCES.items():
            if entry["status"] != "integrated":
                continue
            fetcher = entry["fetcher"]
            self.assertTrue(fetcher, "%s integrated but has no fetcher" % name)
            if fetcher.startswith("scrapers."):
                fn = getattr(scrapers, fetcher.split(".", 1)[1])
            elif fetcher.startswith("keyed."):
                fn = getattr(keyed_datasources, fetcher.split(".", 1)[1])
            else:
                fn = getattr(datasources, fetcher)
            self.assertTrue(callable(fn), "%s fetcher %s not callable" % (name, fetcher))

    def test_no_integrated_entry_needs_a_key(self):
        # An integrated entry may need a key ONLY via the Adam-approved
        # keyed module (fetcher "keyed...."), which reads the key from a
        # mode-600 env file and never hardcodes it. No-account fetchers
        # in datasources.py must never need a key.
        for name, entry in datasources.SOURCES.items():
            if entry["status"] == "integrated" and entry["needs_key"]:
                self.assertTrue(
                    (entry["fetcher"] or "").startswith("keyed."),
                    "%s is integrated and needs a key but its fetcher is "
                    "not in the Adam-approved keyed module" % name)


class TestParsers(unittest.TestCase):
    def test_coingecko(self):
        out = datasources.parse_coingecko_prices(CANNED_COINGECKO)
        self.assertEqual(out["bitcoin"]["price_usd"], 59247)
        self.assertEqual(out["bitcoin"]["change_24h_pct"], -1.2)

    def test_cmc_listings(self):
        out = datasources.parse_cmc_listings(CANNED_CMC)
        self.assertEqual(out[0]["symbol"], "BTC")
        self.assertEqual(out[0]["price_usd"], 59247.0)
        self.assertAlmostEqual(out[0]["market_cap_usd"], 1.19e12)

    def test_fear_greed(self):
        out = datasources.parse_fear_greed(CANNED_FEAR_GREED)
        self.assertEqual(out["latest"]["value"], 10)
        self.assertEqual(out["latest"]["classification"], "Extreme Fear")
        self.assertEqual(len(out["history"]), 2)

    def test_yahoo_chart(self):
        out = datasources.parse_yahoo_chart(CANNED_YAHOO)
        self.assertEqual(out["symbol"], "^GSPC")
        self.assertEqual(out["last_price"], 6800.1)
        self.assertEqual(len(out["closes"]), 2)

    def test_fred_csv(self):
        out = datasources.parse_fred_csv_text(CANNED_FRED_CSV, "CPIAUCSL")
        self.assertEqual(out["series"], "CPIAUCSL")
        self.assertEqual(out["latest"], {"date": "2025-11-01", "value": 325.1})

    def test_fred_csv_bad_header_fails_loudly(self):
        with self.assertRaises(ValueError):
            datasources.parse_fred_csv_text("<html>not a csv</html>", "CPIAUCSL")

    def test_worldbank(self):
        out = datasources.parse_worldbank(CANNED_WORLDBANK)
        self.assertEqual(out[0]["country"], "United States")
        self.assertEqual(out[0]["value"], 29157502000000)

    def test_stablecoins(self):
        out = datasources.parse_defillama_stablecoins(CANNED_STABLECOINS)
        self.assertEqual(out["top"][0]["symbol"], "USDT")
        self.assertAlmostEqual(out["total_usd"], 173512451035.0 + 70000000000.0)

    def test_okx_funding(self):
        out = datasources.parse_okx_funding(CANNED_OKX_FUNDING)
        self.assertAlmostEqual(out["funding_rate"], 0.00005965)
        self.assertEqual(out["inst_id"], "BTC-USDT-SWAP")

    def test_okx_open_interest(self):
        out = datasources.parse_okx_open_interest(CANNED_OKX_OI)
        self.assertAlmostEqual(out["oi_usd"], 1924680023.8)

    def test_deribit(self):
        out = datasources.parse_deribit_book_summary(CANNED_DERIBIT)
        self.assertEqual(out["count"], 1)
        self.assertAlmostEqual(out["total_open_interest"], 36334410.0)

    def test_kraken_ticker(self):
        out = datasources.parse_kraken_ticker(CANNED_KRAKEN, "XBTUSD")
        self.assertEqual(out["last"], 59224.0)
        self.assertEqual(out["ask"], 59224.1)

    def test_coinbase_spot(self):
        out = datasources.parse_coinbase_spot(CANNED_COINBASE)
        self.assertEqual(out["amount"], 59230.195)

    def test_parsers_reject_garbage(self):
        with self.assertRaises(ValueError):
            datasources.parse_coingecko_prices({"bitcoin": {"no_usd": 1}})
        with self.assertRaises(ValueError):
            datasources.parse_fear_greed({"data": []})
        with self.assertRaises(ValueError):
            datasources.parse_okx_funding({"code": "1", "data": []})


class TestFetcherGracefulFailure(unittest.TestCase):
    def test_every_fetcher_fails_gracefully_on_unreachable_host(self):
        calls = [
            lambda: datasources.fetch_coingecko_prices(base_url=BAD_HOST),
            lambda: datasources.fetch_cmc_keyless_listings(base_url=BAD_HOST),
            lambda: datasources.fetch_fear_greed(base_url=BAD_HOST),
            lambda: datasources.fetch_yahoo_chart(base_url=BAD_HOST),
            lambda: datasources.fetch_fred_csv(base_url=BAD_HOST),
            lambda: datasources.fetch_worldbank_indicator(base_url=BAD_HOST),
            lambda: datasources.fetch_defillama_stablecoins(base_url=BAD_HOST),
            lambda: datasources.fetch_okx_funding(base_url=BAD_HOST),
            lambda: datasources.fetch_okx_open_interest(base_url=BAD_HOST),
            lambda: datasources.fetch_deribit_book_summary(base_url=BAD_HOST),
            lambda: datasources.fetch_kraken_ticker(base_url=BAD_HOST),
            lambda: datasources.fetch_coinbase_spot(base_url=BAD_HOST),
        ]
        for call in calls:
            result = call()
            self.assertIsInstance(result, dict)
            self.assertFalse(result["ok"])
            self.assertIn("error", result)
            self.assertTrue(result["error"])


class TestScrapers(unittest.TestCase):
    def setUp(self):
        scrapers._LAST_FETCH.clear()
        scrapers._ROBOTS_CACHE.clear()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_delay_is_respected(self):
        scrapers._enforce_delay("example.com", min_delay=0.3)
        start = time.monotonic()
        scrapers._enforce_delay("example.com", min_delay=0.3)
        self.assertGreaterEqual(time.monotonic() - start, 0.25)

    def test_cache_returns_cached_copy_within_ttl(self):
        page = os.path.join(self.tmp.name, "page.html")
        with open(page, "w", encoding="utf-8") as fh:
            fh.write("<html>version one</html>")
        url = "file://" + page
        first = scrapers.polite_get(url, cache_dir=self.tmp.name, ttl_seconds=3600,
                                    min_delay=0)
        self.assertTrue(first["ok"])
        self.assertFalse(first["from_cache"])
        with open(page, "w", encoding="utf-8") as fh:
            fh.write("<html>version two</html>")
        second = scrapers.polite_get(url, cache_dir=self.tmp.name, ttl_seconds=3600,
                                     min_delay=0)
        self.assertTrue(second["ok"])
        self.assertTrue(second["from_cache"])
        self.assertIn("version one", second["text"])

    def test_cache_expires_after_ttl(self):
        page = os.path.join(self.tmp.name, "page.html")
        with open(page, "w", encoding="utf-8") as fh:
            fh.write("<html>version one</html>")
        url = "file://" + page
        scrapers.polite_get(url, cache_dir=self.tmp.name, ttl_seconds=3600, min_delay=0)
        with open(page, "w", encoding="utf-8") as fh:
            fh.write("<html>version two</html>")
        fresh = scrapers.polite_get(url, cache_dir=self.tmp.name, ttl_seconds=0,
                                    min_delay=0)
        self.assertFalse(fresh["from_cache"])
        self.assertIn("version two", fresh["text"])

    def test_robots_parser(self):
        text = ("User-agent: *\nDisallow: /private/\n\n"
                "User-agent: Twitterbot\nDisallow:\n")
        self.assertEqual(scrapers._parse_robots(text, "CIOS-paper-bot"), ["/private/"])
        self.assertEqual(scrapers._parse_robots(text, "Twitterbot"), [])

    def test_farside_parser_canned_html(self):
        out = scrapers.parse_farside_etf(CANNED_FARSIDE_HTML, "btc")
        self.assertTrue(out["ok"])
        self.assertEqual(out["funds"], ["IBIT", "FBTC"])
        self.assertEqual(out["latest"]["date"], "10 Nov 2026")
        self.assertEqual(out["latest"]["total_usd_m"], 8.8)
        self.assertEqual(out["rows"][0]["flows_usd_m"]["IBIT"], -213.2)

    def test_farside_parser_fails_loudly_without_markers(self):
        out = scrapers.parse_farside_etf("<html><body><p>redesigned page</p></body></html>",
                                         "btc")
        self.assertFalse(out["ok"])
        self.assertIn("IBIT", out["error"])

    def test_farside_scraper_rejects_unknown_asset_loudly(self):
        # Unknown asset is a loud, explicit error, not a crash.
        result = scrapers.scrape_farside_etf_flows(asset="doge",
                                                   cache_dir=self.tmp.name)
        self.assertFalse(result["ok"])
        self.assertIn("doge", result["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
