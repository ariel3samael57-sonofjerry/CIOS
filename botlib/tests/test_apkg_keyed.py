"""Tests for botlib/keyed_datasources.py (Etherscan + CryptoQuant MCP/REST).

Stdlib unittest only. Runnable as `python3 tests/test_keyed_datasources.py`
from /root/cios/botlib. Live fetcher calls are NOT required: parsing is
tested on small canned samples, graceful failure on a missing key, and the
MCP 401 mapping on a stubbed transport. No real API key is used or printed.
"""

"""Package-import mirror of test_keyed_datasources.py: same scenarios, but importing the
modules as botlib.* so coverage.py attributes the executed lines
to the botlib package the gate measures. The original file is
untouched; this file only changes the imports."""



import json
import os
import sys
import tempfile
import unittest
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from botlib import keyed_datasources as kd

CANNED_GAS = {"LastBlock": "26514785", "SafeGasPrice": "0.068705065",
              "ProposeGasPrice": "0.068712082", "FastGasPrice": "0.078757902",
              "suggestBaseFee": "0.068705065", "gasUsedRatio": "0.1,0.2"}

CANNED_ETH_PRICE = {"ethbtc": "0.0277426", "ethbtc_timestamp": "1764340000",
                    "ethusd": "1648.95", "ethusd_timestamp": "1764340000"}

CANNED_CQ_FLOWS = {
    "status": {"error_code": 0, "error_message": ""},
    "result": {"data": [
        {"date": "2026-11-26", "exchange_inflow_total": 100.0,
         "exchange_outflow_total": 90.0, "netflow_total": 10.0},
        {"date": "2026-11-27", "exchange_inflow_total": 120.0,
         "exchange_outflow_total": 80.0, "netflow_total": 40.0},
    ]}}

CANNED_NEWSAPI = {
    "status": "ok", "totalResults": 2,
    "articles": [
        {"source": {"id": "reuters", "name": "Reuters"},
         "title": "Bitcoin rises as ETF inflows climb",
         "description": "Bitcoin gained on Thursday.",
         "url": "https://example.com/a", "publishedAt": "2026-11-28T10:00:00Z"},
        {"source": {"id": None, "name": "CoinDesk"},
         "title": "Ethereum upgrade goes live",
         "description": "",
         "url": "https://example.com/b", "publishedAt": "2026-11-28T09:00:00Z"},
    ]}

CANNED_FRED_OBS = {
    "realtime_start": "2026-11-28", "realtime_end": "2026-11-28",
    "units": "Index 1982-1984=100", "count": 3,
    "observations": [
        {"date": "2026-10-01", "value": "330.123"},
        {"date": "2026-09-01", "value": "329.500"},
        {"date": "2026-08-01", "value": "."},
    ]}

CANNED_FRED_SEARCH = {
    "count": 1,
    "seriess": [
        {"id": "CPIAUCSL", "title": "Consumer Price Index for All Urban Consumers: All Items in U.S. City Average",
         "frequency": "Monthly", "units": "Index 1982-1984=100",
         "observation_start": "1947-01-01", "observation_end": "2026-10-01",
         "popularity": 100},
    ]}

CANNED_MCP_JSON = {"jsonrpc": "2.0", "id": 1,
                   "result": {"protocolVersion": "2024-11-05",
                              "serverInfo": {"name": "cryptoquant-mcp",
                                             "version": "1.0.0"}}}

CANNED_MCP_SSE = (
    "event: message\n"
    "data: {\"jsonrpc\": \"2.0\", \"method\": \"notifications/message\", "
    "\"params\": {\"level\": \"info\"}}\n\n"
    "event: message\n"
    "data: " + json.dumps(CANNED_MCP_JSON) + "\n\n"
)


class TestLoadKey(unittest.TestCase):
    def test_load_key_from_env_file(self):
        with tempfile.NamedTemporaryFile("w", delete=False) as f:
            f.write("# comment\nOTHER_KEY=abc\nETHERSCAN_API_KEY=testkey123\n")
            path = f.name
        try:
            self.assertEqual(kd._load_key("ETHERSCAN_API_KEY", path),
                             "testkey123")
            self.assertIsNone(kd._load_key("MISSING_KEY", path))
        finally:
            os.unlink(path)

    def test_load_key_missing_file_returns_none(self):
        self.assertIsNone(kd._load_key("NOPE", "/tmp/does-not-exist-xyz.env"))


class TestEtherscanParsers(unittest.TestCase):
    def test_parse_gas(self):
        out = kd.parse_etherscan_gas(CANNED_GAS)
        self.assertAlmostEqual(out["safe_gwei"], 0.068705065)
        self.assertAlmostEqual(out["fast_gwei"], 0.078757902)
        self.assertEqual(out["last_block"], 26514785)

    def test_parse_balance(self):
        out = kd.parse_etherscan_balance("1500000000000000000", "0x" + "ab" * 20)
        self.assertEqual(out["balance_wei"], 1500000000000000000)
        self.assertAlmostEqual(out["balance_eth"], 1.5)

    def test_parse_eth_price(self):
        out = kd.parse_etherscan_eth_price(CANNED_ETH_PRICE)
        self.assertAlmostEqual(out["ethusd"], 1648.95)
        self.assertAlmostEqual(out["ethbtc"], 0.0277426)

    def test_balance_rejects_bad_address(self):
        out = kd.fetch_etherscan_balance("not-an-address", key="x")
        self.assertFalse(out["ok"])
        self.assertIn("invalid address", out["error"])


class TestMissingKeyFailsGracefully(unittest.TestCase):
    def setUp(self):
        self._orig = kd._load_key
        kd._load_key = lambda *a: None

    def tearDown(self):
        kd._load_key = self._orig

    def test_etherscan_gas_no_key(self):
        out = kd.fetch_etherscan_gas_price()
        self.assertFalse(out["ok"])
        self.assertIn("no Etherscan API key", out["error"])

    def test_cryptoquant_mcp_initialize_no_key(self):
        out = kd.cq_mcp_initialize()
        self.assertFalse(out["ok"])
        self.assertIn("no CryptoQuant API key", out["error"])

    def test_cryptoquant_rest_no_key(self):
        out = kd.fetch_cryptoquant_exchange_flows()
        self.assertFalse(out["ok"])
        self.assertIn("no CryptoQuant API key", out["error"])

    def test_newsapi_everything_no_key(self):
        out = kd.fetch_newsapi_everything("bitcoin")
        self.assertFalse(out["ok"])
        self.assertIn("no NewsAPI key", out["error"])

    def test_newsapi_top_headlines_no_key(self):
        out = kd.fetch_newsapi_top_headlines(query="bitcoin")
        self.assertFalse(out["ok"])
        self.assertIn("no NewsAPI key", out["error"])

    def test_fred_observations_no_key(self):
        out = kd.fetch_fred_observations("CPIAUCSL")
        self.assertFalse(out["ok"])
        self.assertIn("no FRED API key", out["error"])

    def test_fred_search_no_key(self):
        out = kd.fetch_fred_search("consumer price index")
        self.assertFalse(out["ok"])
        self.assertIn("no FRED API key", out["error"])


class TestFredParsers(unittest.TestCase):
    def test_parse_observations(self):
        out = kd.parse_fred_observations(CANNED_FRED_OBS, "CPIAUCSL")
        self.assertEqual(out["series"], "CPIAUCSL")
        self.assertEqual(out["latest"]["date"], "2026-10-01")
        self.assertAlmostEqual(out["latest"]["value"], 330.123)
        self.assertIsNone(out["rows"][2]["value"])  # "." means missing

    def test_parse_observations_empty_raises(self):
        with self.assertRaises(ValueError):
            kd.parse_fred_observations({"observations": []}, "CPIAUCSL")

    def test_parse_search(self):
        out = kd.parse_fred_search(CANNED_FRED_SEARCH)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["id"], "CPIAUCSL")
        self.assertEqual(out[0]["frequency"], "Monthly")


class TestNewsApiParser(unittest.TestCase):
    def test_parse_articles(self):
        out = kd.parse_newsapi_articles(CANNED_NEWSAPI)
        self.assertEqual(len(out), 2)
        self.assertEqual(out[0]["source"], "Reuters")
        self.assertEqual(out[0]["title"],
                         "Bitcoin rises as ETF inflows climb")
        self.assertEqual(out[1]["source"], "CoinDesk")
        self.assertEqual(out[1]["description"], "")

    def test_parse_empty(self):
        self.assertEqual(kd.parse_newsapi_articles({"articles": []}), [])
        self.assertEqual(kd.parse_newsapi_articles({}), [])


class TestMcpResponseParsing(unittest.TestCase):
    def test_plain_json(self):
        body = json.dumps(CANNED_MCP_JSON).encode("utf-8")
        out = kd._parse_mcp_response(body, "application/json")
        self.assertEqual(out["result"]["protocolVersion"], "2024-11-05")

    def test_sse_stream_takes_last_rpc_response(self):
        out = kd._parse_mcp_response(CANNED_MCP_SSE.encode("utf-8"),
                                     "text/event-stream")
        self.assertEqual(out["result"]["protocolVersion"], "2024-11-05")

    def test_sse_without_response_raises(self):
        with self.assertRaises(ValueError):
            kd._parse_mcp_response(b"event: message\ndata: {\"a\": 1}\n",
                                   "text/event-stream")


class TestMcpAuthMapping(unittest.TestCase):
    def test_401_maps_to_auth_required(self):
        orig = kd._post_json

        def fake_post(*a, **k):
            raise urllib.error.HTTPError("https://mcp.cryptoquant.com/mcp",
                                         401, "Unauthorized", {}, None)
        kd._post_json = fake_post
        try:
            with self.assertRaises(ValueError) as cm:
                kd._mcp_request({"jsonrpc": "2.0", "id": 1,
                                 "method": "initialize", "params": {}},
                                key="dummy")
            self.assertIn("authentication required", str(cm.exception))
        finally:
            kd._post_json = orig


class TestCryptoQuantRestParser(unittest.TestCase):
    def test_parse_flows_latest_row(self):
        out = kd.parse_cryptoquant_flows(CANNED_CQ_FLOWS)
        self.assertEqual(out["rows"], 2)
        self.assertEqual(out["latest"]["date"], "2026-11-27")
        self.assertEqual(out["latest"]["netflow_total"], 40.0)
        self.assertIn("netflow_total", out["fields"])

    def test_parse_flows_empty_raises(self):
        with self.assertRaises(ValueError):
            kd.parse_cryptoquant_flows({"result": {"data": []}})


if __name__ == "__main__":
    unittest.main()
