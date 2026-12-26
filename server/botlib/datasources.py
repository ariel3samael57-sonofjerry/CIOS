"""Free/public financial-data sources for the CIOS paper-trading bots.

Pure stdlib. No credentials are ever sent: every fetcher in this module
calls a public endpoint that needs no account and no key. If a source needs
a key, it is NOT fetched here -- it is listed in SOURCES with access
"free-account" or "paid" and a human must approve it first. Adam-approved
keyed fetchers live in botlib/keyed_datasources.py (keys read from mode-600
env files in /root/.config/cios/, never hardcoded); SOURCES entries for
those providers point at them via the "keyed." fetcher prefix.

STANDING RULE (Adam, 2026-11-28): free APIs needing a signup are never
auto-registered; they go on the list for Adam to approve. Every
free-account entry in SOURCES carries needs_adam_approval=True so any
future agent reading the catalog knows at a glance which ones are waiting
on Adam. Do NOT create accounts, do NOT request API keys, do NOT pay for
anything.

Access values (see also the "APIs and access" table in the run log
~/workspace/financial-data-sources-2026-11-28.md):
  no-account    -- fully public, no key, no signup.
  free-account  -- free signup + free key required; needs_adam_approval=True.
  paid          -- the API (or its useful tier) requires payment.
  no-api        -- no usable API or public feed exists.
access_method: "api" | "scraped" | "none".
status: integrated | usable-not-integrated | paid-only | no-api |
        not-relevant | unverified | blocked.

Related modules (do NOT duplicate their work):
  * botlib/flows.py     -- cross-market flows, multi-currency, DEX pools,
    CoinMarketCap venue discovery (covers DeFiLlama TVL).
  * botlib/sentiment.py, event_study.py, news_strategy.py -- news sentiment.
  * botlib/scrapers.py  -- polite scrapers for sources with no free API
    (Farside ETF flows). Scraping is the fallback, API first.

All fetchers fail gracefully: on any network/parse error they return
{"ok": False, "source": ..., "error": ...} and never raise. They rate-limit
themselves politely per host and never send a credential.
"""

import csv
import datetime
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "CIOS-paper-bot/1.0 (CIOS paper-trading research; public data only)"

# Minimum seconds between calls to the same host. CoinGecko's keyless tier
# is a shared ~5 calls/min pool, so it gets a longer interval.
_MIN_INTERVAL = {
    "api.coingecko.com": 12.0,
    "pro-api.coinmarketcap.com": 5.0,
}
_DEFAULT_MIN_INTERVAL = 2.0
_LAST_CALL = {}


def _enforce_delay(host, min_interval=None):
    if min_interval is None:
        min_interval = _MIN_INTERVAL.get(host, _DEFAULT_MIN_INTERVAL)
    now = time.monotonic()
    last = _LAST_CALL.get(host)
    if last is not None:
        wait = min_interval - (now - last)
        if wait > 0:
            time.sleep(wait)
    _LAST_CALL[host] = time.monotonic()


def _http_get(url, timeout=20):
    """GET url, return (status, bytes) or (None, error-string). Never raises."""
    host = urllib.parse.urlparse(url).hostname or ""
    _enforce_delay(host)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        try:
            detail = exc.read(300).decode("utf-8", "ignore")
        except Exception:
            detail = ""
        return None, "HTTP %s %s" % (exc.code, detail)
    except Exception as exc:  # timeout, DNS, connection refused, ...
        return None, "%s: %s" % (type(exc).__name__, exc)


def _get_json(url, timeout=20):
    status, body = _http_get(url, timeout=timeout)
    if status is None:
        return None, body
    try:
        return json.loads(body.decode("utf-8")), None
    except Exception as exc:
        return None, "bad JSON from %s: %s" % (url, exc)


def _get_text(url, timeout=20):
    status, body = _http_get(url, timeout=timeout)
    if status is None:
        return None, body
    return body.decode("utf-8", "ignore"), None


def _fail(source, error):
    return {"ok": False, "source": source, "error": str(error)}


def _num(value):
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Catalog
# ---------------------------------------------------------------------------

_CATEGORIES = (
    "market-data", "on-chain", "derivatives", "macro", "fund-flows",
    "news-sentiment", "bonds-rates", "commodities-real-assets", "other",
)
_ACCESSES = ("no-account", "free-account", "paid", "no-api")
_METHODS = ("api", "scraped", "none")
_STATUSES = (
    "integrated", "usable-not-integrated", "paid-only", "no-api",
    "not-relevant", "unverified", "blocked",
)
_REQUIRED_FIELDS = (
    "category", "what_it_provides", "access", "access_method", "needs_key",
    "api_url", "usable_for", "status", "notes", "signup_notes", "cost",
    "needs_adam_approval", "fetcher", "scrape",
)


def _entry(category, what, access, method, needs_key, url, usable_for,
           status, notes="", signup_notes="", cost="", fetcher=None,
           scrape=None):
    return {
        "category": category,
        "what_it_provides": what,
        "access": access,
        "access_method": method,
        "needs_key": needs_key,
        "api_url": url,
        "usable_for": usable_for,
        "status": status,
        "notes": notes,
        "signup_notes": signup_notes,
        "cost": cost,
        # STANDING RULE (Adam, 2026-11-28): free-account APIs wait on Adam.
        "needs_adam_approval": access == "free-account",
        "fetcher": fetcher,
        "scrape": scrape,
    }


SOURCES = {
    # ---- 1. Market data ----
    "coingecko": _entry(
        "market-data", "Crypto prices, market caps, volumes, trending, global stats; 50+ endpoints",
        "no-account", "api", False, "https://api.coingecko.com/api/v3",
        "strategy, validation, flow", "integrated",
        "Keyless public API verified live from server 2026-11-28 (BTC $59,247). Shared IP pool ~5 calls/min; fetcher enforces 12s/host. Demo plan (free key, 10k calls/mo, 100/min) and Pro (from $29/mo billed yearly) exist but are NOT used.",
        fetcher="fetch_coingecko_prices"),
    "coinmarketcap-keyless": _entry(
        "market-data", "Crypto listings, quotes, global metrics, Fear & Greed, DEX pairs; 35 keyless endpoints",
        "no-account", "api", False, "https://pro-api.coinmarketcap.com/public-api",
        "strategy, validation, flow, sentiment", "integrated",
        "Keyless public API verified live from server 2026-11-28 (BTC listing returned). Free Basic key tier exists (15,000 credits/mo, 50 req/min, email signup) -- needs Adam approval, NOT registered.",
        fetcher="fetch_cmc_keyless_listings"),
    "coinpaprika": _entry(
        "market-data", "Crypto prices, market caps, OHLCV, tickers",
        "no-account", "api", False, "https://api.coinpaprika.com/v1",
        "strategy, validation", "unverified",
        "Free, no key per public docs; NOT probed live from the server 2026-11-28."),
    "kraken-public": _entry(
        "market-data", "Spot tickers, OHLC, order book, trades for the bots' own venue",
        "no-account", "api", False, "https://api.kraken.com/0/public",
        "strategy, validation", "integrated",
        "Public endpoints verified live from server 2026-11-28 (XBTUSD ticker). No key for public market data; private/trading endpoints are out of scope (paper bot never trades live).",
        fetcher="fetch_kraken_ticker"),
    "coinbase-public": _entry(
        "market-data", "Spot prices, exchange rates, historic candles",
        "no-account", "api", False, "https://api.coinbase.com/v2",
        "strategy, validation", "integrated",
        "Spot price endpoint verified live from server 2026-11-28 (BTC $59,230).",
        fetcher="fetch_coinbase_spot"),
    "bitfinex-public": _entry(
        "market-data", "Spot tickers, candles, order book, funding stats",
        "no-account", "api", False, "https://api-pub.bitfinex.com/v2",
        "strategy, validation", "usable-not-integrated",
        "Ticker verified live from server 2026-11-28 (BTC $59,289). Not wired into a fetcher yet -- 30 min of work, same pattern as Kraken."),
    "binance-public": _entry(
        "market-data", "Spot + futures market data, funding, open interest, liquidations",
        "no-account", "api", False, "https://api.binance.com/api/v3",
        "strategy, flow, derivatives", "blocked",
        "Spot/futures endpoints return HTTP 451 from this server (geo-blocked, 2026-11-28). May work from another region; do NOT assume. OKX/Deribit cover the same derivatives data from here."),
    "bybit-public": _entry(
        "market-data", "Spot + linear-perp tickers, funding, open interest",
        "no-account", "api", False, "https://api.bybit.com/v5",
        "strategy, derivatives", "blocked",
        "Returns HTTP 403 from this server (2026-11-28). May work elsewhere; OKX covers the same data from here."),
    "hyperliquid-public": _entry(
        "market-data", "Perp-DEX market meta, prices, funding, open interest (POST info API)",
        "no-account", "api", False, "https://api.hyperliquid.xyz/info",
        "strategy, derivatives, flow", "usable-not-integrated",
        "POST info endpoint verified live from server 2026-11-28 (universe returned). Not wired into a fetcher yet -- needs a POST body, ~1h of work."),
    "geckoterminal": _entry(
        "market-data", "On-chain DEX pools, tokens, trades, OHLCV (all chains)",
        "no-account", "api", False, "https://api.geckoterminal.com/api/v2",
        "flow, strategy", "usable-not-integrated",
        "Top-pools endpoint verified live from server 2026-11-28. Overlaps flows.py DEX coverage; wire in only if a venue is missing from DeFiLlama."),
    "yahoo-finance": _entry(
        "market-data", "Equities, indices, FX, commodities futures, bonds (^GSPC, GC=F, EURUSD=X, ^TNX)",
        "no-account", "api", False, "https://query1.finance.yahoo.com/v8/finance/chart",
        "strategy, flow, validation", "integrated",
        "Unofficial public chart endpoint, no key; verified live from server 2026-11-28 (^GSPC, gold, EURUSD). No official free API; endpoint is undocumented and could change -- fetcher fails loudly on unexpected shape.",
        fetcher="fetch_yahoo_chart"),
    "stooq": _entry(
        "market-data", "Free daily CSV history for stocks, indices, FX, commodities",
        "no-account", "none", False, "https://stooq.com/q/d/l/?s=%5Espx&i=d",
        "strategy, validation", "blocked",
        "Returns a JavaScript browser-verification wall to automated requests (2026-11-28). Do NOT bypass. Yahoo chart endpoint covers the same data."),
    "alpha-vantage": _entry(
        "market-data", "Stocks, FX, crypto, technical indicators, news sentiment",
        "free-account", "api", True, "https://www.alphavantage.co/query",
        "strategy, sentiment", "unverified",
        "Free key, 25 requests/day on the free tier. NOT probed live; NOT registered.",
        signup_notes="Email signup at alphavantage.co/support/#api-key; key emailed instantly, no card. Free tier: 25 req/day, 5 req/min."),
    "twelve-data": _entry(
        "market-data", "Stocks, FX, crypto, ETFs, fundamentals, real-time + historical",
        "free-account", "api", True, "https://api.twelvedata.com",
        "strategy, validation", "unverified",
        "Free key, 800 credits/day, 8 req/min on the free tier. NOT probed live; NOT registered.",
        signup_notes="Email signup; free plan 800 credits/day, no card."),
    "finnhub": _entry(
        "market-data", "Real-time stocks/FX/crypto, candles, news, earnings, sentiment",
        "free-account", "api", True, "https://finnhub.io/api/v1",
        "strategy, sentiment", "unverified",
        "Free key, 60 calls/min. NOT probed live; NOT registered.",
        signup_notes="Email signup; free tier 60 calls/min, no card."),
    "tiingo": _entry(
        "market-data", "Stocks + crypto EOD/intraday prices, fundamentals, news",
        "free-account", "api", True, "https://api.tiingo.com",
        "strategy, validation", "unverified",
        "Free key with limited daily calls. NOT probed live; NOT registered.",
        signup_notes="Email signup; free tier limited (500 symbols/day EOD per docs)."),
    "polygon-io": _entry(
        "market-data", "US stocks/options/forex/crypto aggregates, snapshots, tick data",
        "free-account", "api", True, "https://api.polygon.io",
        "strategy, validation", "unverified",
        "Free tier is delayed (15-min) data only; real-time needs paid. NOT probed live; NOT registered.",
        signup_notes="Email signup; free tier delayed data, 5 req/min.",
        cost="Real-time from $29/mo (Stocks Starter, publicly listed)"),
    "nasdaq-data-link": _entry(
        "market-data", "Nasdaq datasets incl. free ones (e.g. FRED mirror, retail, commodities)",
        "free-account", "api", True, "https://data.nasdaq.com/api/v3",
        "strategy, validation", "unverified",
        "Free key; some datasets free, most premium. NOT probed live; NOT registered.",
        signup_notes="Email signup (Nasdaq account); free API key, no card."),
    "fmp": _entry(
        "market-data", "Stocks, financial statements, ratios, analyst data, crypto/forex",
        "free-account", "api", True, "https://financialmodelingprep.com/api/v3",
        "strategy, validation", "unverified",
        "Free tier 250 requests/day. NOT probed live; NOT registered.",
        signup_notes="Email signup; free tier 250 req/day, no card."),
    "tradingview": _entry(
        "market-data", "Charts, screeners, indicators (web platform)",
        "no-api", "none", False, "https://www.tradingview.com",
        "not-relevant", "no-api",
        "No public data API; data is behind the web app / widgets. Not usable by the bots."),

    # ---- 2. On-chain ----
    "defillama-tvl": _entry(
        "on-chain", "DeFi TVL by protocol/chain, DEX volumes, yields, stablecoins, fees",
        "no-account", "api", False, "https://api.llama.fi",
        "flow", "usable-not-integrated",
        "Covered by botlib/flows.py (DEX pools, TVL) -- do NOT duplicate here. Chains endpoint verified live 2026-11-28."),
    "etherscan": _entry(
        "on-chain", "Ethereum: balances, txns, gas, token transfers, ETH price, supply",
        "free-account", "api", True, "https://api.etherscan.io/v2/api",
        "flow, validation", "integrated",
        "Key provided by Adam 2026-11-28; stored mode 600 at /root/.config/cios/etherscan.env (ETHERSCAN_API_KEY). Fetcher in botlib/keyed_datasources.py (gas price, balance, ETH price). Verified live 2026-11-28: gas oracle + ETH price returned real data. V1 endpoints deprecated. Free tier: 5 calls/sec, 100,000 calls/day.",
        signup_notes="Email signup at etherscan.io/apis; free key, no card. Free tier: 5 calls/sec, 100,000 calls/day.",
        fetcher="keyed.fetch_etherscan_gas_price"),
    "bscscan": _entry(
        "on-chain", "BNB Chain explorer data (same Etherscan V2 family)",
        "free-account", "api", True, "https://api.etherscan.io/v2/api",
        "flow", "unverified",
        "Same free Etherscan V2 key covers BSC (chainid 56). Key provided by Adam 2026-11-28 (stored mode 600 at /root/.config/cios/etherscan.env); use fetch_etherscan_balance(..., chainid=56). NOT probed live.",
        signup_notes="Same free Etherscan account/key as etherscan; no separate signup."),
    "solscan": _entry(
        "on-chain", "Solana: balances, txns, token accounts, programs",
        "free-account", "api", True, "https://public-api.solscan.io",
        "flow", "unverified",
        "Free key (public endpoint tier). NOT probed live; NOT registered.",
        signup_notes="Email signup at solscan.io; free API key, no card."),
    "blockchain-info": _entry(
        "on-chain", "Bitcoin network stats: hash rate, tx count, fees, market price",
        "no-account", "api", False, "https://api.blockchain.info/stats",
        "flow, validation", "usable-not-integrated",
        "Stats endpoint verified live from server 2026-11-28 (hash rate, n_tx, market price). Not wired into a fetcher yet -- trivial JSON, ~15 min."),
    "mempool-space": _entry(
        "on-chain", "Bitcoin mempool fees, blocks, tx stats, hashrate",
        "no-account", "api", False, "https://mempool.space/api",
        "flow, validation", "usable-not-integrated",
        "Fee endpoint verified live from server 2026-11-28 (fastest 6 sat/vB). Not wired into a fetcher yet -- trivial JSON, ~15 min."),
    "glassnode": _entry(
        "on-chain", "On-chain metrics: active addresses, exchange flows, SOPR, MVRV, whale wallets",
        "paid", "api", True, "https://api.glassnode.com/v1",
        "flow, strategy", "paid-only",
        "Free tier is nearly empty (a handful of demo metrics). Full metrics are paid.",
        cost="Standard from $39/mo (publicly listed); Advanced higher. Verify before relying."),
    "cryptoquant": _entry(
        "on-chain", "Exchange inflows/outflows, whale alerts, miner flows, stablecoin reserves",
        "free-account", "api", True, "https://api.cryptoquant.com/v1/",
        "flow, strategy", "unverified",
        "PRIMARY path is the MCP server https://mcp.cryptoquant.com/mcp (Streamable HTTP, 9 tools; Adam 2026-11-28: 'Better yet https://mcp.cryptoquant.com/mcp'). REST https://api.cryptoquant.com/v1/ is the fallback. BOTH need the API key, which is STILL PENDING from Adam (fetcher reads CRYPTOQUANT_API_KEY from /root/.config/cios/cryptoquant.env, mode 600). MCP endpoint verified live 2026-11-28: bare requests get 401 'Authorization required. Please authenticate via OAuth.' Free Basic plan (10,000 credits/mo, 10/min, 30-day history) EXCLUDES on-chain data -- exchange flows / whale / miner need Professional. Free gives market data + research (free while MCP is in beta).",
        signup_notes="Email signup at cryptoquant.com/sign-up; free Basic plan, no card. On-chain data needs Professional (paid).",
        fetcher="keyed.cryptoquant_query_data"),
    "dune": _entry(
        "on-chain", "Community SQL queries over decoded on-chain data (all chains)",
        "free-account", "api", True, "https://api.dune.com/api/v1",
        "flow, validation", "unverified",
        "Free tier exists (query credits). NOT probed live; NOT registered.",
        signup_notes="Email signup; free tier with monthly query credits, no card."),
    "santiment": _entry(
        "on-chain", "On-chain + social metrics, whale transactions, dev activity, sentiment",
        "paid", "api", True, "https://api.santiment.net/graphql",
        "sentiment, flow", "paid-only",
        "API is paid; free web charts are limited. No free API tier of practical use.",
        cost="Pro from $49/mo (publicly listed). Verify before relying."),
    "whale-alert": _entry(
        "on-chain", "Large crypto transfers (whale wallets, exchange in/out) in near real time",
        "free-account", "api", True, "https://api.whale-alert.io/v1",
        "flow, sentiment", "unverified",
        "Free plan with limited calls. NOT probed live; NOT registered.",
        signup_notes="Email signup; free plan, no card."),

    # ---- 3. Derivatives ----
    "okx-public": _entry(
        "derivatives", "Perp funding rates, open interest, mark prices (spot + swap tickers too)",
        "no-account", "api", False, "https://www.okx.com/api/v5/public",
        "derivatives, strategy, flow", "integrated",
        "Public endpoints verified live from server 2026-11-28 (BTC funding 0.00005965, OI $1.92B). Best no-key replacement for Coinglass from this server.",
        fetcher="fetch_okx_funding"),
    "deribit-public": _entry(
        "derivatives", "BTC/ETH options + futures book summary: OI, mark price, bid/ask, IV inputs",
        "no-account", "api", False, "https://www.deribit.com/api/v2/public",
        "derivatives, strategy", "integrated",
        "Book-summary endpoint verified live from server 2026-11-28 (BTC options + futures OI). No key for public endpoints.",
        fetcher="fetch_deribit_book_summary"),
    "coinglass-api": _entry(
        "derivatives", "Aggregated OI, funding, liquidations, long/short, ETF flows, options max pain (30 exchanges)",
        "paid", "api", True, "https://open-api-v4.coinglass.com",
        "derivatives, flow", "paid-only",
        "No free API tier (verified live: no-key call returns 'API key missing'). Website pages are free to read but data is not in static HTML (Next.js), so not scrapable either.",
        cost="Hobbyist $29/mo (30 req/min, personal use); Startup $79/mo; Standard $299/mo; Professional $699/mo (publicly listed)."),
    "coinglass-website": _entry(
        "derivatives", "Same derivatives data as the API, as free web pages",
        "no-account", "none", False, "https://www.coinglass.com/FundingRate",
        "derivatives", "blocked",
        "Page returns 200 but the data is NOT in the HTML (Next.js client-side load; no fundingRate/BTCUSDT markers in 203KB fetched 2026-11-28). Not scrapable without a browser/JS. Gap."),
    "velo-data": _entry(
        "derivatives", "Futures OI, funding, liquidations, options flow",
        "paid", "api", True, "https://api.velo.xyz",
        "derivatives", "paid-only",
        "API is paid; website has some free charts. NOT probed live.",
        cost="API from $199/mo (publicly listed). Verify before relying."),
    "coinalyze": _entry(
        "derivatives", "Futures OI, funding, liquidations, aggregated per exchange",
        "free-account", "api", True, "https://api.coinalyze.net/v1",
        "derivatives", "unverified",
        "Free tier exists (limited). NOT probed live; NOT registered.",
        signup_notes="Email signup; free tier, no card."),
    "cme-group": _entry(
        "derivatives", "CME BTC/ETH futures OI, volume, commitment-of-traders (institutional positioning)",
        "no-api", "none", False, "https://www.cmegroup.com",
        "derivatives, flow", "no-api",
        "No free public API. CFTC COT data (which covers CME positioning) is public via CFTC/FRED instead -- see FRED."),

    # ---- 4. Macro / economic ----
    "fred-csv": _entry(
        "macro", "800k+ US macro series via CSV download: GDP, CPI, unemployment, yields, spreads (no key)",
        "no-account", "api", False, "https://fred.stlouisfed.org/graph/fredgraph.csv",
        "macro, strategy, validation", "integrated",
        "CSV endpoint verified live from server 2026-11-28 (GDP, CPIAUCSL, DGS10, UNRATE all returned). No key for CSV; JSON API needs a free key (see fred-api). Note: FRED terms forbid using the API to train AI systems and forbid caching -- the bots read it for trading signals, they do not train on it and do not redistribute it.",
        fetcher="fetch_fred_csv"),
    "fred-api": _entry(
        "macro", "Same 800k+ FRED series as JSON API: search, observations, releases, vintages",
        "free-account", "api", True, "https://api.stlouisfed.org/fred",
        "macro, strategy", "integrated",
        "Key provided by Adam 2026-11-28; stored mode 600 at /root/.config/cios/fred.env (FRED_API_KEY). Fetcher in botlib/keyed_datasources.py (observations, search, vintages). Verified live 2026-11-28: CPIAUCSL observations returned real data. Free key, 120 req/min. Terms: do not use the API to train AI systems and do not cache/redistribute -- the bots read it for trading signals only.",
        signup_notes="Free account at fredaccount.stlouisfed.org (email + password); request a 32-char key on the API Keys page. No card. 120 req/min.",
        fetcher="keyed.fetch_fred_observations"),
    "worldbank": _entry(
        "macro", "Global development indicators: GDP, inflation, trade, population (16k+ indicators, all countries)",
        "no-account", "api", False, "https://api.worldbank.org/v2",
        "macro, flow", "integrated",
        "Verified live from server 2026-11-28 (US GDP returned). No key, no signup.",
        fetcher="fetch_worldbank_indicator"),
    "imf-sdmx": _entry(
        "macro", "IMF data: IFS, WEO, BOP, government finance, FX reserves (SDMX API)",
        "no-account", "api", False, "https://api.imf.org/external/sdmx/2.1",
        "macro, flow", "unverified",
        "Public SDMX API, no key per IMF docs. NOT probed live from the server 2026-11-28."),
    "bis-sdmx": _entry(
        "macro", "BIS: central-bank rates, credit, FX, debt securities, property prices (SDMX API)",
        "no-account", "api", False, "https://stats.bis.org/api/v1",
        "macro, bonds-rates", "unverified",
        "Public SDMX/JSON API, no key per BIS docs. NOT probed live from the server 2026-11-28."),
    "ecb-sdmx": _entry(
        "macro", "ECB: euro-area yield curves, rates, money supply, balance sheet (SDMX API)",
        "no-account", "api", False, "https://data-api.ecb.europa.eu/service/data",
        "macro, bonds-rates", "usable-not-integrated",
        "Yield-curve SDMX-JSON verified live from server 2026-11-28. Not wired into a fetcher yet -- SDMX-JSON parsing, ~1h."),
    "bank-of-england": _entry(
        "macro", "BoE: Bank Rate, gilt yields, money/credit (IADB CSV downloads)",
        "no-account", "api", False, "https://www.bankofengland.co.uk/boeapps/database",
        "macro, bonds-rates", "unverified",
        "CSV download endpoint exists; page returned 200 HTML in probe 2026-11-28 but CSV parsing not verified. Treat as unverified."),
    "bls-api": _entry(
        "macro", "US BLS: CPI, PPI, employment, wages (public API v2)",
        "free-account", "api", True, "https://api.bls.gov/publicAPI/v2",
        "macro", "unverified",
        "25 queries/day without a key, 500/day with a free key. FRED already mirrors the headline BLS series, so this is a fallback. NOT registered.",
        signup_notes="Email signup at data.bls.gov/registrationEngine; free key, no card. 500 queries/day with key."),
    "bea-api": _entry(
        "macro", "US BEA: GDP by industry/region, trade, personal income",
        "free-account", "api", True, "https://apps.bea.gov/api/data",
        "macro", "unverified",
        "Free key. FRED mirrors headline BEA series. NOT probed live; NOT registered.",
        signup_notes="Email signup at apps.bea.gov/API/signup; free key, no card."),
    "oecd-sdmx": _entry(
        "macro", "OECD: GDP, CPI, unemployment, MEI for 38 member countries (SDMX API)",
        "no-account", "api", False, "https://sdmx.oecd.org/public/rest",
        "macro", "unverified",
        "Public SDMX API, no key per OECD docs. NOT probed live from the server 2026-11-28."),

    # ---- 5. Fund flows ----
    "farside-etf": _entry(
        "fund-flows", "US spot BTC + ETH ETF daily net flows per fund (IBIT, FBTC, ETHA, ...) and totals",
        "no-account", "scraped", False, "https://farside.co.uk/btc/",
        "flow, strategy", "integrated",
        "No API; public HTML table verified live from server 2026-11-28 (dated rows, IBIT header). robots.txt restricts only Twitterbot (empty Disallow) -- our honest UA is allowed. Scraper lives in botlib/scrapers.py, daily poll, cached.",
        fetcher="scrapers.scrape_farside_etf_flows",
        scrape={"url": "https://farside.co.uk/btc/",
                "extracts": "per-fund daily net flow ($m) + total, latest date",
                "poll_interval": "daily (86400s)"}),
    "defillama-stablecoins": _entry(
        "fund-flows", "Stablecoin circulating supply by issuer (USDT, USDC, ...) -- minting/burning = flow signal",
        "no-account", "api", False, "https://stablecoins.llama.fi/stablecoins",
        "flow, strategy", "integrated",
        "Verified live from server 2026-11-28 (USDT $173.5B circulating). Distinct from flows.py TVL coverage -- this is supply, not TVL.",
        fetcher="fetch_defillama_stablecoins"),
    "sec-edgar": _entry(
        "fund-flows", "SEC filings: 13F institutional holdings, ETF holdings, company financials (full-text + submissions APIs)",
        "no-account", "api", False, "https://data.sec.gov/submissions",
        "flow, validation", "unverified",
        "Public, no key; SEC asks for an honest User-Agent and max 10 req/sec. NOT probed live from the server 2026-11-28."),
    "etfdb-vettafi": _entry(
        "fund-flows", "ETF flows, holdings, screener (etfdb.com / vettafi.com)",
        "no-api", "none", False, "https://etfdb.com",
        "flow", "no-api",
        "No free public API; flow data is on web pages, some behind account walls. Farside + DeFiLlama cover the bots' ETF/stablecoin flow needs."),

    # ---- 6. News / sentiment ----
    "fear-greed": _entry(
        "news-sentiment", "Crypto Fear & Greed Index (daily value + classification)",
        "no-account", "api", False, "https://api.alternative.me/fng/",
        "sentiment, strategy", "integrated",
        "Verified live from server 2026-11-28 (value 10, Extreme Fear). No key. Feeds botlib/sentiment.py as a feature.",
        fetcher="fetch_fear_greed"),
    "gdelt": _entry(
        "news-sentiment", "Global news event database: article lists, tone, themes, counts (DOC API)",
        "no-account", "api", False, "https://api.gdeltproject.org/api/v2/doc/doc",
        "sentiment, strategy", "usable-not-integrated",
        "No-key DOC API exists; probe 2026-11-28 returned HTTP 429 (rate-limited at that moment). Retry with backoff; wire in as a news source for sentiment.py, ~2h."),
    "newsapi": _entry(
        "news-sentiment", "News headlines from 80k+ sources (everything + top-headlines endpoints)",
        "free-account", "api", True, "https://newsapi.org/v2",
        "sentiment", "integrated",
        "Key provided by Adam 2026-11-28; stored mode 600 at /root/.config/cios/newsapi.env (NEWSAPI_KEY). Fetcher in botlib/keyed_datasources.py (everything + top-headlines; key in X-Api-Key header, never in the URL). Verified live 2026-11-28: everything/bitcoin returned real headlines. Wired into krakenbot.webintel collect() as the 'newsapi' source (~4 calls/day). Free tier: 100 requests/day, no card.",
        signup_notes="Email signup at newsapi.org/register; free developer key, no card. 100 req/day.",
        fetcher="keyed.fetch_newsapi_everything"),
    "gnews": _entry(
        "news-sentiment", "News headlines search API",
        "free-account", "api", True, "https://gnews.io/api/v4",
        "sentiment", "unverified",
        "Free key: 100 requests/day. Alternative to NewsAPI. NOT probed live; NOT registered.",
        signup_notes="Email signup at gnews.io; free key, no card. 100 req/day."),
    "reddit-api": _entry(
        "news-sentiment", "Reddit posts/comments (crypto subs) for social sentiment",
        "free-account", "api", True, "https://oauth.reddit.com",
        "sentiment", "unverified",
        "Needs an OAuth app (free, developer account). Rate limits tightened since 2023; free tier is limited. NOT probed live; NOT registered.",
        signup_notes="Free Reddit account + create an app at reddit.com/prefs/apps (no card) to get client id/secret for OAuth."),
    "google-trends": _entry(
        "news-sentiment", "Search-interest trends (e.g. 'bitcoin' searches) -- retail attention proxy",
        "no-api", "none", False, "https://trends.google.com",
        "sentiment", "no-api",
        "No official API. Unofficial pytrends scrapes the site and breaks often; not used. A trends proxy is a nice-to-have, not a gap that blocks anything."),
    "stocktwits": _entry(
        "news-sentiment", "Stock/crypto social streams + sentiment (public streams API)",
        "no-account", "api", False, "https://api.stocktwits.com/api/2/streams",
        "sentiment", "unverified",
        "Public streams endpoints need no key per docs. NOT probed live from the server 2026-11-28."),

    # ---- 7. Bonds / rates ----
    "treasury-direct": _entry(
        "bonds-rates", "US Treasury auction results, daily yield curve rates, debt outstanding (XML/JSON APIs)",
        "no-account", "api", False, "https://api.fiscaldata.treasury.gov/services/api/fiscal_service",
        "bonds-rates, macro", "unverified",
        "FiscalData API is public, no key per Treasury docs. FRED already covers headline yields (DGS10, T10Y2Y). NOT probed live 2026-11-28."),

    # ---- 8. Commodities / real assets ----
    "eia-api": _entry(
        "commodities-real-assets", "US EIA: oil/gas inventories, production, prices, storage",
        "free-account", "api", True, "https://api.eia.gov/v2",
        "macro, strategy", "unverified",
        "Free key. Yahoo (CL=F) covers headline oil for now. NOT probed live; NOT registered.",
        signup_notes="Email signup at eia.gov/opendata/register.php; free key, no card."),
    "baltic-dry-index": _entry(
        "commodities-real-assets", "Baltic Dry Index -- global shipping/freight demand proxy",
        "no-api", "none", False, "https://www.baltic-exchange.com",
        "macro, flow", "no-api",
        "No free public API. Republishers (TradingEconomics etc.) are paywalled or block scraping. FRED has no BDI series. Gap -- record only."),
    "drewry-wci": _entry(
        "commodities-real-assets", "Drewry World Container Index -- container freight rates",
        "no-api", "none", False, "https://www.drewry.co.uk",
        "macro, flow", "no-api",
        "No free public API; weekly index is published on the website. Gap -- record only."),

}


# ---------------------------------------------------------------------------
# Parsers (pure functions over canned/live payloads; unit-tested)
# ---------------------------------------------------------------------------

def parse_coingecko_prices(payload):
    """payload: {coin_id: {usd, usd_24h_change}} -> {coin_id: {price_usd, change_24h}}."""
    out = {}
    if not isinstance(payload, dict):
        raise ValueError("CoinGecko payload is not a dict")
    for coin_id, vals in payload.items():
        if not isinstance(vals, dict) or "usd" not in vals:
            raise ValueError("CoinGecko payload missing usd for %r" % coin_id)
        out[coin_id] = {
            "price_usd": _num(vals["usd"]),
            "change_24h_pct": _num(vals.get("usd_24h_change")),
        }
    return out


def parse_cmc_listings(payload):
    """payload: {"data": [listing]} -> [{symbol, price_usd, market_cap_usd, volume_24h_usd, change_24h_pct}]."""
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ValueError("CoinMarketCap payload has no data list")
    out = []
    for item in payload["data"]:
        quote = item.get("quote", {}).get("USD", {})
        if "price" not in quote:
            raise ValueError("CoinMarketCap listing missing USD price: %r" % item.get("symbol"))
        out.append({
            "symbol": item.get("symbol"),
            "name": item.get("name"),
            "price_usd": _num(quote.get("price")),
            "market_cap_usd": _num(quote.get("market_cap")),
            "volume_24h_usd": _num(quote.get("volume_24h")),
            "change_24h_pct": _num(quote.get("percent_change_24h")),
        })
    return out


def parse_fear_greed(payload):
    """payload: {"data": [{value, value_classification, timestamp}]} -> latest + history."""
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list) or not payload["data"]:
        raise ValueError("Fear & Greed payload has no data list")
    rows = []
    for row in payload["data"]:
        if "value" not in row or "value_classification" not in row:
            raise ValueError("Fear & Greed row missing value/classification")
        rows.append({
            "value": int(row["value"]),
            "classification": row["value_classification"],
            "timestamp": int(row["timestamp"]),
        })
    return {"latest": rows[0], "history": rows}


def parse_yahoo_chart(payload):
    """payload: Yahoo chart JSON -> {symbol, currency, last_price, closes:[{date, close}]}."""
    try:
        result = payload["chart"]["result"][0]
    except (KeyError, IndexError, TypeError):
        raise ValueError("Yahoo chart payload has no chart.result[0]")
    meta = result.get("meta", {})
    stamps = result.get("timestamp") or []
    closes = ((result.get("indicators", {}).get("quote") or [{}])[0].get("close") or [])
    series = []
    for ts, close in zip(stamps, closes):
        series.append({
            "date": datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).date().isoformat(),
            "close": _num(close),
        })
    if not series:
        raise ValueError("Yahoo chart payload has no close series for %r" % meta.get("symbol"))
    return {
        "symbol": meta.get("symbol"),
        "currency": meta.get("currency"),
        "last_price": series[-1]["close"],
        "closes": series,
    }


def parse_fred_csv_text(text, series_id, limit=30):
    """FRED fredgraph.csv text -> {series, latest:{date, value}, rows:[{date, value}]} (last `limit` rows)."""
    if not text or not text.startswith("observation_date,"):
        raise ValueError("FRED CSV missing 'observation_date,' header (got %r)" % text[:80])
    rows = []
    reader = csv.DictReader(io.StringIO(text))
    if series_id not in (reader.fieldnames or []):
        raise ValueError("FRED CSV has no column %r (columns: %s)" % (series_id, reader.fieldnames))
    for row in reader:
        rows.append({"date": row["observation_date"], "value": _num(row.get(series_id))})
    if not rows:
        raise ValueError("FRED CSV for %s has no rows" % series_id)
    rows = rows[-limit:]
    return {"series": series_id, "latest": rows[-1], "rows": rows}


def parse_worldbank(payload):
    """World Bank API payload [meta, [observations]] -> [{country, date, value, indicator}]."""
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise ValueError("World Bank payload is not [meta, observations]")
    out = []
    for row in payload[1]:
        out.append({
            "country": (row.get("country") or {}).get("value"),
            "date": row.get("date"),
            "value": _num(row.get("value")),
            "indicator": (row.get("indicator") or {}).get("value"),
        })
    return out


def parse_defillama_stablecoins(payload):
    """payload: {"peggedAssets": [...]} -> {total_usd, top:[{name, symbol, circulating_usd}]}."""
    assets = payload.get("peggedAssets") if isinstance(payload, dict) else None
    if not isinstance(assets, list) or not assets:
        raise ValueError("DeFiLlama stablecoins payload has no peggedAssets list")
    rows = []
    for asset in assets:
        circ = (asset.get("circulating") or {}).get("peggedUSD")
        if circ is None:
            continue
        rows.append({
            "name": asset.get("name"),
            "symbol": asset.get("symbol"),
            "circulating_usd": _num(circ),
        })
    rows.sort(key=lambda r: r["circulating_usd"] or 0, reverse=True)
    total = sum(r["circulating_usd"] or 0 for r in rows)
    return {"total_usd": total, "top": rows[:10], "count": len(rows)}


def parse_okx_funding(payload):
    """OKX funding-rate payload -> {inst_id, funding_rate, funding_time}."""
    if not isinstance(payload, dict) or payload.get("code") != "0" or not payload.get("data"):
        raise ValueError("OKX funding payload not code 0 with data: %r" % str(payload)[:200])
    row = payload["data"][0]
    if "fundingRate" not in row:
        raise ValueError("OKX funding payload missing fundingRate")
    return {
        "inst_id": row.get("instId"),
        "funding_rate": _num(row.get("fundingRate")),
        "funding_time": row.get("fundingTime"),
    }


def parse_okx_open_interest(payload):
    """OKX open-interest payload -> {inst_id, oi_usd, oi_contracts, ts}."""
    if not isinstance(payload, dict) or payload.get("code") != "0" or not payload.get("data"):
        raise ValueError("OKX open-interest payload not code 0 with data: %r" % str(payload)[:200])
    row = payload["data"][0]
    if "oiUsd" not in row:
        raise ValueError("OKX open-interest payload missing oiUsd")
    return {
        "inst_id": row.get("instId"),
        "oi_usd": _num(row.get("oiUsd")),
        "oi_contracts": _num(row.get("oi")),
        "ts": row.get("ts"),
    }


def parse_deribit_book_summary(payload):
    """Deribit book-summary payload -> {instruments:[...], total_open_interest, count}."""
    if not isinstance(payload, dict) or not isinstance(payload.get("result"), list):
        raise ValueError("Deribit payload has no result list")
    rows = []
    for row in payload["result"]:
        if "instrument_name" not in row or "open_interest" not in row:
            raise ValueError("Deribit row missing instrument_name/open_interest")
        rows.append({
            "instrument": row["instrument_name"],
            "mark_price": _num(row.get("mark_price")),
            "open_interest": _num(row.get("open_interest")),
            "bid": _num(row.get("bid_price")),
            "ask": _num(row.get("ask_price")),
            "last": _num(row.get("last")),
        })
    rows.sort(key=lambda r: r["open_interest"] or 0, reverse=True)
    return {
        "instruments": rows,
        "total_open_interest": sum(r["open_interest"] or 0 for r in rows),
        "count": len(rows),
    }


def parse_kraken_ticker(payload, pair):
    """Kraken ticker payload -> {pair, last, ask, bid, volume_24h, vwap_24h}."""
    result = payload.get("result") if isinstance(payload, dict) else None
    if not isinstance(result, dict) or not result:
        raise ValueError("Kraken ticker payload has no result: %r" % str(payload)[:200])
    key = next(iter(result))
    row = result[key]
    try:
        return {
            "pair": key,
            "last": _num(row["c"][0]),
            "ask": _num(row["a"][0]),
            "bid": _num(row["b"][0]),
            "volume_24h": _num(row["v"][1]),
            "vwap_24h": _num(row["p"][1]),
        }
    except (KeyError, IndexError, TypeError):
        raise ValueError("Kraken ticker payload missing fields for %r" % pair)


def parse_coinbase_spot(payload):
    """Coinbase spot payload -> {base, currency, amount}."""
    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(data, dict) or "amount" not in data:
        raise ValueError("Coinbase spot payload has no data.amount")
    return {
        "base": data.get("base"),
        "currency": data.get("currency"),
        "amount": _num(data.get("amount")),
    }


# ---------------------------------------------------------------------------
# Fetchers (no-account public endpoints only; each fails gracefully)
# ---------------------------------------------------------------------------

def fetch_coingecko_prices(ids=("bitcoin", "ethereum", "solana"), vs="usd",
                           base_url="https://api.coingecko.com/api/v3"):
    """Crypto spot prices via CoinGecko keyless API. ids are CoinGecko ids."""
    url = "%s/simple/price?ids=%s&vs_currencies=%s&include_24hr_change=true" % (
        base_url, ",".join(ids), vs)
    payload, err = _get_json(url)
    if err:
        return _fail("coingecko", err)
    try:
        return {"ok": True, "source": "coingecko", "data": parse_coingecko_prices(payload)}
    except ValueError as exc:
        return _fail("coingecko", exc)


def fetch_cmc_keyless_listings(limit=10,
                               base_url="https://pro-api.coinmarketcap.com/public-api"):
    """Top crypto listings via CoinMarketCap keyless public API."""
    url = "%s/v1/cryptocurrency/listings/latest?limit=%d&convert=USD" % (base_url, limit)
    payload, err = _get_json(url)
    if err:
        return _fail("coinmarketcap-keyless", err)
    try:
        return {"ok": True, "source": "coinmarketcap-keyless",
                "data": parse_cmc_listings(payload)}
    except ValueError as exc:
        return _fail("coinmarketcap-keyless", exc)


def fetch_fear_greed(limit=7, base_url="https://api.alternative.me"):
    """Crypto Fear & Greed Index via alternative.me (no key)."""
    url = "%s/fng/?limit=%d" % (base_url, limit)
    payload, err = _get_json(url)
    if err:
        return _fail("fear-greed", err)
    try:
        return {"ok": True, "source": "fear-greed", "data": parse_fear_greed(payload)}
    except ValueError as exc:
        return _fail("fear-greed", exc)


def fetch_yahoo_chart(symbol="^GSPC", range_="5d", interval="1d",
                      base_url="https://query1.finance.yahoo.com/v8/finance/chart"):
    """TradFi/commodity/FX closes via Yahoo's public chart endpoint (no key)."""
    url = "%s/%s?range=%s&interval=%s" % (
        base_url, urllib.parse.quote(symbol, safe=""), range_, interval)
    payload, err = _get_json(url)
    if err:
        return _fail("yahoo-finance", err)
    try:
        return {"ok": True, "source": "yahoo-finance", "data": parse_yahoo_chart(payload)}
    except ValueError as exc:
        return _fail("yahoo-finance", exc)


def fetch_fred_csv(series_id="CPIAUCSL", limit=30,
                   base_url="https://fred.stlouisfed.org/graph/fredgraph.csv"):
    """One FRED series via the no-key CSV download. Single series only."""
    url = "%s?id=%s" % (base_url, urllib.parse.quote(series_id, safe=""))
    text, err = _get_text(url)
    if err:
        return _fail("fred-csv", err)
    try:
        return {"ok": True, "source": "fred-csv",
                "data": parse_fred_csv_text(text, series_id, limit=limit)}
    except ValueError as exc:
        return _fail("fred-csv", exc)


def fetch_worldbank_indicator(country="US", indicator="NY.GDP.MKTP.CD",
                              per_page=5,
                              base_url="https://api.worldbank.org/v2"):
    """One World Bank indicator for one country (no key)."""
    url = "%s/country/%s/indicator/%s?format=json&per_page=%d" % (
        base_url, country, indicator, per_page)
    payload, err = _get_json(url)
    if err:
        return _fail("worldbank", err)
    try:
        return {"ok": True, "source": "worldbank", "data": parse_worldbank(payload)}
    except ValueError as exc:
        return _fail("worldbank", exc)


def fetch_defillama_stablecoins(base_url="https://stablecoins.llama.fi"):
    """Stablecoin circulating supply (all issuers) via DeFiLlama (no key)."""
    url = "%s/stablecoins?includePrices=false" % base_url
    payload, err = _get_json(url)
    if err:
        return _fail("defillama-stablecoins", err)
    try:
        return {"ok": True, "source": "defillama-stablecoins",
                "data": parse_defillama_stablecoins(payload)}
    except ValueError as exc:
        return _fail("defillama-stablecoins", exc)


def fetch_okx_funding(inst_id="BTC-USDT-SWAP",
                      base_url="https://www.okx.com/api/v5/public"):
    """Perp funding rate via OKX public API (no key)."""
    url = "%s/funding-rate?instId=%s" % (base_url, urllib.parse.quote(inst_id, safe=""))
    payload, err = _get_json(url)
    if err:
        return _fail("okx-public", err)
    try:
        return {"ok": True, "source": "okx-public", "data": parse_okx_funding(payload)}
    except ValueError as exc:
        return _fail("okx-public", exc)


def fetch_okx_open_interest(inst_id="BTC-USDT-SWAP",
                            base_url="https://www.okx.com/api/v5/public"):
    """Perp open interest via OKX public API (no key)."""
    url = "%s/open-interest?instType=SWAP&instId=%s" % (
        base_url, urllib.parse.quote(inst_id, safe=""))
    payload, err = _get_json(url)
    if err:
        return _fail("okx-public", err)
    try:
        return {"ok": True, "source": "okx-public",
                "data": parse_okx_open_interest(payload)}
    except ValueError as exc:
        return _fail("okx-public", exc)


def fetch_deribit_book_summary(currency="BTC", kind="option",
                               base_url="https://www.deribit.com/api/v2/public"):
    """Options/futures open interest via Deribit public API (no key)."""
    url = "%s/get_book_summary_by_currency?currency=%s&kind=%s" % (
        base_url, currency, kind)
    payload, err = _get_json(url)
    if err:
        return _fail("deribit-public", err)
    try:
        return {"ok": True, "source": "deribit-public",
                "data": parse_deribit_book_summary(payload)}
    except ValueError as exc:
        return _fail("deribit-public", exc)


def fetch_kraken_ticker(pair="XBTUSD", base_url="https://api.kraken.com/0/public"):
    """Spot ticker via Kraken public API (no key)."""
    url = "%s/Ticker?pair=%s" % (base_url, urllib.parse.quote(pair, safe=""))
    payload, err = _get_json(url)
    if err:
        return _fail("kraken-public", err)
    try:
        return {"ok": True, "source": "kraken-public",
                "data": parse_kraken_ticker(payload, pair)}
    except ValueError as exc:
        return _fail("kraken-public", exc)


def fetch_coinbase_spot(base="BTC", currency="USD",
                        base_url="https://api.coinbase.com/v2"):
    """Spot price via Coinbase public API (no key)."""
    url = "%s/prices/%s-%s/spot" % (base_url, base, currency)
    payload, err = _get_json(url)
    if err:
        return _fail("coinbase-public", err)
    try:
        return {"ok": True, "source": "coinbase-public",
                "data": parse_coinbase_spot(payload)}
    except ValueError as exc:
        return _fail("coinbase-public", exc)


# Fetchers that belong to SOURCES entries marked integrated, by source name.
FETCHERS = {
    "coingecko": fetch_coingecko_prices,
    "coinmarketcap-keyless": fetch_cmc_keyless_listings,
    "kraken-public": fetch_kraken_ticker,
    "coinbase-public": fetch_coinbase_spot,
    "yahoo-finance": fetch_yahoo_chart,
    "fred-csv": fetch_fred_csv,
    "worldbank": fetch_worldbank_indicator,
    "defillama-stablecoins": fetch_defillama_stablecoins,
    "okx-public": fetch_okx_funding,
    "deribit-public": fetch_deribit_book_summary,
    "fear-greed": fetch_fear_greed,
}


def fetch_all_free_snapshot():
    """One daily snapshot: call each integrated free fetcher once.

    Returns {"generated_at": ISO-UTC, "sources": {name: fetcher-result}}.
    The Farside ETF scraper (botlib/scrapers.py) is intentionally NOT called
    here -- it is a daily scrape with its own cache; call
    scrapers.scrape_farside_etf_flows() separately on the daily schedule.
    A fetcher that fails returns {"ok": False, ...} and never stops the rest.
    """
    snapshot = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "sources": {},
    }
    calls = [
        ("coingecko", lambda: fetch_coingecko_prices()),
        ("coinmarketcap-keyless", lambda: fetch_cmc_keyless_listings(limit=10)),
        ("fear-greed", lambda: fetch_fear_greed(limit=7)),
        ("yahoo-sp500", lambda: fetch_yahoo_chart("^GSPC")),
        ("yahoo-gold", lambda: fetch_yahoo_chart("GC=F")),
        ("yahoo-eurusd", lambda: fetch_yahoo_chart("EURUSD=X")),
        ("fred-cpi", lambda: fetch_fred_csv("CPIAUCSL")),
        ("fred-dgs10", lambda: fetch_fred_csv("DGS10")),
        ("fred-unrate", lambda: fetch_fred_csv("UNRATE")),
        ("worldbank-gdp-us", lambda: fetch_worldbank_indicator("US", "NY.GDP.MKTP.CD")),
        ("defillama-stablecoins", lambda: fetch_defillama_stablecoins()),
        ("okx-btc-funding", lambda: fetch_okx_funding("BTC-USDT-SWAP")),
        ("okx-btc-oi", lambda: fetch_okx_open_interest("BTC-USDT-SWAP")),
        ("deribit-btc-options", lambda: fetch_deribit_book_summary("BTC", "option")),
        ("kraken-btc", lambda: fetch_kraken_ticker("XBTUSD")),
        ("coinbase-btc", lambda: fetch_coinbase_spot("BTC", "USD")),
    ]
    for name, call in calls:
        try:
            snapshot["sources"][name] = call()
        except Exception as exc:  # belt and braces -- fetchers should not raise
            snapshot["sources"][name] = {"ok": False, "source": name, "error": str(exc)}
    return snapshot


if __name__ == "__main__":
    print(json.dumps(fetch_all_free_snapshot(), indent=2, default=str)[:4000])
