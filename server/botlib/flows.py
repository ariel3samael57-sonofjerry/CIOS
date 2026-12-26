"""Cross-market capital flow analysis for the CIOS paper-trading bots.

PAPER ONLY. This module never places orders, never touches keys, .env
files, wallets, PaperGuard, or any live-trading switch. It only reads
price/volume data and computes flow statistics that the strategy
framework and the evolve loops can consume like any other signal.

What it is
----------
The bots trade crypto (Kraken) and forex (OANDA read-only prices), but
prices move because money rotates *between* markets. This module
measures that rotation from price + volume alone:

* ``flow_proxy``      -- per-bar money-flow proxy (close-location /
  typical-price money flow + a volume-weighted direction measure).
* ``flow_map``        -- window net flow per market, ranked, with the
  strongest source -> destination rotations.
* ``cross_market_correlations`` -- pairwise flow/return correlations at
  lags 0..max_lag: which market's flow *leads* which market's price.
* ``risk_on_off``     -- risk-on / risk-off regime score in [-1, 1].
* ``flow_signals``    -- per-bar +1/-1/0 positions for a traded asset,
  in the strategy framework's interface.
* ``currency_strength_index`` -- per-currency strength from the forex
  pairs (no currency gets special status; USD is one of many).
* ``correlation_in_currency`` / ``currency_robustness`` -- re-test a
  cross-market correlation in EUR / JPY / ... terms and flag patterns
  that only hold in USD terms.
* ``pool_flow`` / ``pool_flow_signal`` / ``chain_rollup`` -- DEX
  liquidity-pool flows (TVL in/out, growing vs draining pools) and a
  per-chain roll-up, so the flow map sees money moving between chains.
* ``fetch_free_daily`` / ``fetch_free_pool_data`` / ``fetch_free_fx`` --
  free public data fetchers (Yahoo Finance chart JSON, DeFiLlama,
  Frankfurter/ECB). No credential, no signup, no payment. Every
  fetcher fails gracefully with ``{"error": ...}`` when unreachable.

Multi-currency / global by design (Adam, 2026-11-28)
----------------------------------------------------
* Currencies: EUR, JPY, GBP, CHF, CAD, AUD, NZD, CNY, USD plus the
  other majors the forex arm tracks (93 FX pairs). Currency
  strength/weakness is itself a flow signal: yen carry-trade flows
  (JPY funding -> higher-yield currencies), eurozone capital movement,
  safe-haven flows into CHF/JPY, commodity-currency flows (AUD/CAD
  tied to commodity prices).
* Cross-currency flows: a flow has a currency leg as well as an asset
  leg (e.g. EUR-denominated bonds -> USD equities, JPY -> AUD).
  ``cross_currency_flow`` represents each rotation as
  (source market + source currency) -> (destination market +
  destination currency) where the data allows, and
  ``currency_pair_flows`` tracks the forex arm's pair flows alongside
  asset-class flows.
* Global markets, not just US: US, European, Asian and emerging
  equities sit side by side in ``MARKET_PROXIES``.
* Robustness: ``correlation_in_currency`` re-denominates a
  correlation in another currency; ``currency_robustness`` flags
  USD-only patterns instead of presenting them as universal.

Relation to the other shared-library modules
--------------------------------------------
``krakenbot/macrointel.py`` already computes *return* correlations
(FRED + Yahoo + Stooq + Frankfurter + Kraken daily OHLC) and a
risk/dollar regime. This module is complementary, not a duplicate: it
is *flow*-based (price x volume money flow, pool TVL, currency
strength) and plugs into the strategy framework as signals. Where the
parallel ``botlib/`` build (indicators.py, strategies.py with a
``REGISTRY`` and ``generate_signals(ohlc) -> list[int]``, backtest.py,
validate.py, advanced.py, self_analysis.py, news-sentiment) exists,
use ``register_flow_strategies(registry)``; where it does not exist
yet, the module is fully standalone -- the registration helper
accepts any dict-like registry and documents the hook (see
``register_flow_strategies``).

Data sources actually verified reachable from cios-worker-1
(2026-11-28, before this module was written)
-------------------------------------------------------------
* Yahoo Finance chart JSON (query1/query2.finance.yahoo.com, no key):
  WORKS. Daily OHLCV for SPY, QQQ, TLT, IEF, GLD, DBC, VNQ, UUP,
  BTC-USD, ETH-USD, EWG, EWJ, EEM, FXE/FXY/FXA/FXC. FX pairs
  (EURUSD=X, DX-Y.NYB) and ^VIX return closes but volume = 0, so
  forex flow is measured from price moves, not volume.
* Stooq free CSV: BLOCKED from the server (JS proof-of-work browser
  challenge, also seen failing as stooq_DXY / stooq_GOLD in the intel
  pipeline's log since 2026-11-24). Not used; no bypass attempted.
* Kraken public OHLC (api.kraken.com, no key): WORKS, and
  /root/cios/data/ohlc/ already holds 5m + 15m CSVs for 52 pairs
  (2026-11-14..28 for the majors).
* OANDA: STILL DOWN (HTTP 520, maintenance) on 2026-11-28 ~14:10 ET;
  forexbot/state/candles-cache.json is still ``{}`` and the paper
  loop has made 0 trades. No OANDA data is used here.
* DeFiLlama free API (api.llama.fi, yields.llama.fi, no key): WORKS.
  /protocols, /tvl/<slug>, /overview/dexs, yields /pools all return.
* Frankfurter/ECB (api.frankfurter.app, no key): WORKS (EUR-based
  daily reference rates, 2026-11-27).
* CoinMarketCap: public rankings pages + monthly exchange reports
  used (via web search / text fetch) to discover venues; see
  ``TRACKED_VENUES``. CMC's own API needs a key for live data, so
  live venue data comes from DeFiLlama, not CMC.

Standing rule (Adam, 2026-11-28): a free API that needs a signup /
account is NEVER auto-registered. Such APIs go on the "APIs and
access" list in the run log for Adam to approve one by one. Scraping
is an authorised fallback only for public data (never behind a login
or paywall), at a reasonable rate, respecting robots.txt, with honest
identification; if a site actively blocks automated access (bot
detection, CAPTCHA), do NOT fight or bypass it -- it is a gap. Stooq
falls in that category: blocked, not bypassed.

Pure stdlib only.
"""

from __future__ import annotations

import csv
import json
import math
import os
import time
import urllib.error
import urllib.parse
import urllib.request

__all__ = [
    "MARKET_PROXIES", "CURRENCIES", "RISK_ON_MARKETS", "RISK_OFF_MARKETS",
    "TRACKED_VENUES", "TRACKED_DEXS", "TRACKED_CEXS",
    "returns", "flow_proxy", "flow_zscore", "flow_map",
    "cross_market_correlations", "correlation_in_currency",
    "currency_robustness", "risk_on_off", "currency_strength_index",
    "currency_pair_flows", "cross_currency_flow",
    "flow_signals", "flow_momentum", "flow_leader",
    "register_flow_strategies",
    "pool_flow", "pool_flow_signal", "chain_rollup",
    "fetch_free_daily", "fetch_free_pool_data", "fetch_free_fx",
    "fetch_kraken_daily_ohlc",
    "load_kraken_ohlc", "aggregate_to_daily",
]

# ---------------------------------------------------------------------------
# Market / currency universe
# ---------------------------------------------------------------------------
# Yahoo symbol per market proxy. "currency" is the denomination of the
# proxy; "region" is the geography. Volume-bearing ETFs are used wherever
# possible because flow_proxy needs volume; index symbols (^GSPC, ^VIX,
# DX-Y.NYB) and FX pairs have no volume on Yahoo and are flagged so.
MARKET_PROXIES = {
    # equities -- global, not just US
    "equities_us":   {"symbol": "SPY", "region": "US",     "currency": "USD",
                      "asset_class": "equities", "risk": "on",  "volume": True},
    "equities_eu":   {"symbol": "EWG", "region": "Europe", "currency": "EUR",
                      "asset_class": "equities", "risk": "on",  "volume": True},
    "equities_asia": {"symbol": "EWJ", "region": "Asia",   "currency": "JPY",
                      "asset_class": "equities", "risk": "on",  "volume": True},
    "equities_em":   {"symbol": "EEM", "region": "Emerging", "currency": "USD",
                      "asset_class": "equities", "risk": "on",  "volume": True},
    "equities_nasdaq": {"symbol": "QQQ", "region": "US",   "currency": "USD",
                      "asset_class": "equities", "risk": "on",  "volume": True},
    # bonds
    "bonds_us_long": {"symbol": "TLT", "region": "US",     "currency": "USD",
                      "asset_class": "bonds", "risk": "off", "volume": True},
    "bonds_us_mid":  {"symbol": "IEF", "region": "US",     "currency": "USD",
                      "asset_class": "bonds", "risk": "off", "volume": True},
    # commodities / gold
    "commodities":    {"symbol": "DBC", "region": "Global", "currency": "USD",
                      "asset_class": "commodities", "risk": "on", "volume": True},
    "gold":           {"symbol": "GLD", "region": "Global", "currency": "USD",
                      "asset_class": "commodities", "risk": "off", "volume": True},
    "oil":            {"symbol": "USO", "region": "Global", "currency": "USD",
                      "asset_class": "commodities", "risk": "on", "volume": True},
    # crypto -- Yahoo spot proxy; Kraken on-disk OHLC is the primary source
    "crypto_btc":     {"symbol": "BTC-USD", "region": "Global", "currency": "USD",
                      "asset_class": "crypto", "risk": "on", "volume": True},
    "crypto_eth":     {"symbol": "ETH-USD", "region": "Global", "currency": "USD",
                      "asset_class": "crypto", "risk": "on", "volume": True},
    # real estate via REITs (no direct free REIT price/volume series)
    "real_estate":    {"symbol": "VNQ", "region": "US",     "currency": "USD",
                      "asset_class": "real_estate", "risk": "on", "volume": True},
    # currencies -- volume-bearing currency ETFs (USD is one leg among many)
    "dollar":         {"symbol": "UUP", "region": "Global", "currency": "USD",
                      "asset_class": "forex", "risk": "off", "volume": True},
    "euro":           {"symbol": "FXE", "region": "Europe", "currency": "EUR",
                      "asset_class": "forex", "risk": "neutral", "volume": True},
    "yen":            {"symbol": "FXY", "region": "Asia",   "currency": "JPY",
                      "asset_class": "forex", "risk": "off", "volume": True},
    "aussie":         {"symbol": "FXA", "region": "Asia",   "currency": "AUD",
                      "asset_class": "forex", "risk": "on", "volume": True},
    "loonie":         {"symbol": "FXC", "region": "Americas", "currency": "CAD",
                      "asset_class": "forex", "risk": "on", "volume": True},
}

# All major currencies in the equations. USD is listed alphabetically
# among the others -- it gets no special status anywhere in this module.
CURRENCIES = ["AUD", "CAD", "CHF", "CNY", "EUR", "GBP", "JPY",
              "NZD", "SEK", "USD"]
# The forex arm tracks 93 FX pairs (see /root/cios/forexbot/state/
# instruments.json, 141 instruments incl. indices/commodities/bonds).
# FX price series for the majors come from Yahoo (EURUSD=X, USDJPY=X,
# GBPUSD=X, USDCHF=X, USDCAD=X, AUDUSD=X, NZDUSD=X, USDCNY=X) -- closes
# only, no volume -- plus Frankfurter/ECB daily reference rates.

RISK_ON_MARKETS = [m for m, p in MARKET_PROXIES.items() if p["risk"] == "on"]
RISK_OFF_MARKETS = [m for m, p in MARKET_PROXIES.items() if p["risk"] == "off"]

# ---------------------------------------------------------------------------
# Tracked venues (CoinMarketCap scour, 2026-11-28 -- see run log)
# ---------------------------------------------------------------------------
# Sources: CMC June + August 2026 monthly exchange reports (top-11 CEX
# by spot+derivatives volume, $4.2-4.7T/month) and CMC's DEX rankings /
# DEX weekly-volume reports. Venues are added only where a FREE public
# data source exists (DeFiLlama for DEXs and for CEX TVL; Kraken public
# API for Kraken itself). "data_source" names that source.
# GAPS (significant on CMC, no free public data -- documented, not faked):
#  * CEX order-book depth for any CEX: no free public depth feed found.
#  * CEX exchange-wallet (on-chain) flows per exchange: CMC's own flow
#    table is sourced from DeFiLlama; DeFiLlama CEX TVL is the free
#    proxy used here instead.
#  * CoinUp.io / Echobit (CMC spot-volume table #2/#3, ~$9-10B/day but
#    <2k weekly visits and low liquidity scores): reported volume looks
#    unreliable; NOT added as trusted venues.
#  * Hyperliquid / Aster perps volume: DeFiLlama tracks Hyperliquid TVL
#    and perps volume; Aster is tracked via DeFiLlama protocols.
TRACKED_VENUES = [
    # --- CEX (CMC top 11, June/Aug 2026 reports) ---
    {"name": "Binance",   "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #1, ~40% of tracked volume"},
    {"name": "OKX",       "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #2, ~16%"},
    {"name": "Bybit",     "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #3-4, ~10%"},
    {"name": "Gate",      "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #4-5, ~9%"},
    {"name": "MEXC",      "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #5, ~9-11%"},
    {"name": "Bitget",    "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #6, ~6.6%"},
    {"name": "KuCoin",    "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #7, ~2.3%"},
    {"name": "HTX",       "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #8, ~2.2%"},
    {"name": "Coinbase",  "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #9 (with Deribit), ~1.5%"},
    {"name": "Crypto.com", "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #10, ~1.4%"},
    {"name": "Upbit",     "type": "CEX", "chain": None, "data_source": "defillama_tvl",
     "note": "CMC #11, ~0.6%, spot only"},
    {"name": "Kraken",    "type": "CEX", "chain": None, "data_source": "kraken_public_api",
     "note": "Our own crypto venue; public OHLC + on-disk CSVs"},
    # --- DEX, broad Web3 coverage (CMC DEX rankings + DeFiLlama) ---
    {"name": "Uniswap",     "type": "DEX", "chain": "Ethereum", "data_source": "defillama",
     "note": "v3+v4; also Base/Arbitrum/Polygon deployments"},
    {"name": "Uniswap",     "type": "DEX", "chain": "Base",     "data_source": "defillama",
     "note": "Uniswap v3 (Base) -- CMC DEX top 10"},
    {"name": "PancakeSwap", "type": "DEX", "chain": "BSC",      "data_source": "defillama",
     "note": "CMC DEX #1-2 by weekly volume; v2+v3"},
    {"name": "PancakeSwap", "type": "DEX", "chain": "Solana",   "data_source": "defillama",
     "note": "PancakeSwap Solana deployment"},
    {"name": "Raydium",     "type": "DEX", "chain": "Solana",   "data_source": "defillama",
     "note": "CMC DEX top 3-5; CLMM + CPMM"},
    {"name": "Meteora",     "type": "DEX", "chain": "Solana",   "data_source": "defillama",
     "note": "DLMM; CMC DEX top 10 by 30d volume"},
    {"name": "Orca",        "type": "DEX", "chain": "Solana",   "data_source": "defillama",
     "note": "CMC DEX top 10"},
    {"name": "PumpSwap",    "type": "DEX", "chain": "Solana",   "data_source": "defillama",
     "note": "CMC DEX ~14.6% share in latest snapshot; Pump.fun AMM"},
    {"name": "Curve",       "type": "DEX", "chain": "Ethereum", "data_source": "defillama",
     "note": "Stablecoin specialist; CMC DEX top 10"},
    {"name": "Aerodrome",   "type": "DEX", "chain": "Base",     "data_source": "defillama",
     "note": "CMC DEX top 5 by weekly volume"},
    {"name": "SushiSwap",   "type": "DEX", "chain": "Ethereum", "data_source": "defillama",
     "note": "Multi-chain; original brief venue"},
    {"name": "Hyperliquid", "type": "DEX", "chain": None,       "data_source": "defillama",
     "note": "Perps/orderbook DEX; CMC DEX rankings"},
    {"name": "Aster",       "type": "DEX", "chain": "BSC",      "data_source": "defillama",
     "note": "Orderbook perps DEX; CMC DEX #1 in one snapshot"},
    {"name": "Cetus",       "type": "DEX", "chain": "Sui",      "data_source": "defillama",
     "note": "Sui AMM; CMC DEX weekly-volume list"},
    {"name": "LFJ",         "type": "DEX", "chain": "Avalanche", "data_source": "defillama",
     "note": "Avalanche AMM (ex-Trader Joe); CMC DEX list"},
    {"name": "Byreal",      "type": "DEX", "chain": "Solana",   "data_source": "defillama",
     "note": "Solana DEX; CMC DEX rankings (Jun 2025 launch)"},
]
TRACKED_DEXS = [v for v in TRACKED_VENUES if v["type"] == "DEX"]
TRACKED_CEXS = [v for v in TRACKED_VENUES if v["type"] == "CEX"]

# ---------------------------------------------------------------------------
# Small stats helpers (stdlib only)
# ---------------------------------------------------------------------------

def _mean(xs):
    xs = [x for x in xs if x is not None and math.isfinite(x)]
    return sum(xs) / len(xs) if xs else 0.0


def _stdev(xs):
    xs = [x for x in xs if x is not None and math.isfinite(x)]
    if len(xs) < 2:
        return 0.0
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def _pearson(xs, ys):
    """Pearson correlation of two equal-length series (0.0 if degenerate)."""
    pairs = [(x, y) for x, y in zip(xs, ys)
             if x is not None and y is not None
             and math.isfinite(x) and math.isfinite(y)]
    if len(pairs) < 3:
        return 0.0
    mx, my = _mean([p[0] for p in pairs]), _mean([p[1] for p in pairs])
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(sum((x - mx) ** 2 for x, y in pairs) *
                    sum((y - my) ** 2 for x, y in pairs))
    return num / den if den > 0 else 0.0


def returns(prices):
    """Simple per-bar returns; first bar is 0.0. Length == len(prices)."""
    out = [0.0]
    for prev, cur in zip(prices, prices[1:]):
        if prev and prev != 0 and cur is not None:
            out.append(cur / prev - 1.0)
        else:
            out.append(0.0)
    return out


def log_returns(prices):
    out = [0.0]
    for prev, cur in zip(prices, prices[1:]):
        if prev and prev > 0 and cur and cur > 0:
            out.append(math.log(cur / prev))
        else:
            out.append(0.0)
    return out


# ---------------------------------------------------------------------------
# Flow proxy
# ---------------------------------------------------------------------------

def flow_proxy(prices, volumes, highs=None, lows=None, opens=None,
               volume_is_currency=False):
    """Per-bar money-flow proxy from price and volume alone.

    Two measures are combined per bar:

    * close-location money flow: typical price x volume x CLV, where
      CLV = ((close-low) - (high-close)) / (high-low) in [-1, 1] when
      highs/lows are given. CLV > 0 means the close was in the upper
      half of the bar's range (buying pressure into the close).
    * volume-weighted direction: when no highs/lows are available,
      direction is sign(close - open) if opens are given, else
      sign(close - previous close); flow = volume x typical price
      x direction.

    ``volume_is_currency``: set True when the volume series is ALREADY
    in currency units (Yahoo reports BTC-USD / ETH-USD volume in USD,
    not in coins). Then the price multiplier is skipped -- flow =
    volume x CLV (or x direction) -- otherwise crypto flows would be
    overstated by ~5 orders of magnitude and swamp every other market.

    Returns a list of per-bar flows in currency units (price x volume),
    positive = net inflow pressure, negative = outflow pressure.
    Length == len(prices). Bars with missing/zero volume give 0.0.
    """
    n = len(prices)
    flows = []
    for i in range(n):
        c = prices[i]
        v = volumes[i] if i < len(volumes) else 0.0
        if c is None or v is None or v == 0:
            flows.append(0.0)
            continue
        if highs is not None and lows is not None:
            h, l = highs[i], lows[i]
            if h is not None and l is not None and h > l:
                clv = ((c - l) - (h - c)) / (h - l)
                typical = (h + l + c) / 3.0
            else:
                clv, typical = 0.0, c
            flows.append(v * clv if volume_is_currency
                         else typical * v * clv)
        else:
            if opens is not None and opens[i] is not None:
                direction = 1.0 if c > opens[i] else (-1.0 if c < opens[i] else 0.0)
            elif i > 0 and prices[i - 1]:
                direction = 1.0 if c > prices[i - 1] else (-1.0 if c < prices[i - 1] else 0.0)
            else:
                direction = 0.0
            flows.append(v * direction if volume_is_currency
                         else c * v * direction)
    return flows


def flow_zscore(flows, window=20):
    """Rolling z-score of a flow series (0.0 until `window` bars).

    Z-scoring makes flows comparable across markets whose absolute
    money-flow scales differ by orders of magnitude (SPY vs FXA).
    """
    out = []
    for i in range(len(flows)):
        if i + 1 < window:
            out.append(0.0)
            continue
        w = flows[max(0, i - window + 1):i + 1]
        sd = _stdev(w)
        out.append((flows[i] - _mean(w)) / sd if sd > 0 else 0.0)
    return out


# ---------------------------------------------------------------------------
# Flow map
# ---------------------------------------------------------------------------

def flow_map(flows_by_market, window=None):
    """Build a source -> destination flow map for a window.

    ``flows_by_market``: {market: [per-bar flow, ...]} (all series
    aligned to the same bars; shorter series are used as-is).
    ``window``: number of trailing bars to sum (default: all bars).

    Returns a dict with:
      markets   -- {market: {"net_flow", "share", "rank"}} ranked by
                   net flow (rank 1 = strongest net inflow). "share"
                   is net_flow / sum(|net_flow|) so shares sum in
                   magnitude to 1.
      rotations -- strongest loser -> gainer pairs, each
                   {"from_market", "to_market", "magnitude",
                    "from_currency", "to_currency"} (currency legs from
                   MARKET_PROXIES where known), ranked by magnitude.
      gainers / losers -- ranked market name lists.
      total_inflow / total_outflow -- sums of positive / negative nets.
    """
    nets = {}
    for market, series in flows_by_market.items():
        s = series[-window:] if window else series
        nets[market] = sum(x for x in s if x is not None and math.isfinite(x))
    total_abs = sum(abs(v) for v in nets.values()) or 1.0
    ranked = sorted(nets.items(), key=lambda kv: kv[1], reverse=True)
    markets = {}
    for rank, (m, net) in enumerate(ranked, start=1):
        markets[m] = {"net_flow": net, "share": net / total_abs, "rank": rank}
    gainers = [m for m, v in ranked if v > 0]
    losers = [m for m, v in ranked if v < 0]
    rotations = []
    for loser in losers:
        for gainer in gainers:
            mag = min(abs(nets[loser]), nets[gainer])
            rotations.append({
                "from_market": loser, "to_market": gainer, "magnitude": mag,
                "from_currency": MARKET_PROXIES.get(loser, {}).get("currency"),
                "to_currency": MARKET_PROXIES.get(gainer, {}).get("currency"),
            })
    rotations.sort(key=lambda r: r["magnitude"], reverse=True)
    return {
        "markets": markets,
        "rotations": rotations,
        "gainers": gainers,
        "losers": losers,
        "total_inflow": sum(v for v in nets.values() if v > 0),
        "total_outflow": sum(v for v in nets.values() if v < 0),
    }


# ---------------------------------------------------------------------------
# Cross-market correlations / lead-lag
# ---------------------------------------------------------------------------

def cross_market_correlations(flows_by_market, prices_by_market, max_lag=5):
    """Pairwise flow -> return correlations at lags 0..max_lag.

    For ordered pair (A, B) and lag L: corr(flow_A[t], return_B[t+L]).
    L > 0 means A's flow *leads* B's price by L bars; L < 0 means B's
    flow leads A's price (reported from the other direction instead).

    Returns {"matrix": {(a, b): {lag: corr}}, "leads": [...]} where each
    lead entry is {"from_market", "to_market", "best_lag", "corr",
    "direction"} ("A leads B" when best_lag > 0), sorted by |corr|.
    Only the best-lag entry per ordered pair is listed; use the matrix
    for the full lag curve. Self-pairs are included in the matrix but
    not in "leads".
    """
    rets = {m: returns(p) for m, p in prices_by_market.items()}
    markets = sorted(set(flows_by_market) & set(rets))
    matrix, leads = {}, []
    for a in markets:
        for b in markets:
            fa, rb = flows_by_market[a], rets[b]
            n = min(len(fa), len(rb))
            lag_corrs = {}
            for lag in range(0, max_lag + 1):
                if lag == 0:
                    lag_corrs[0] = _pearson(fa[:n], rb[:n])
                else:
                    lag_corrs[lag] = _pearson(fa[:n - lag], rb[lag:n])
            matrix[(a, b)] = lag_corrs
            if a != b:
                best_lag = max(lag_corrs, key=lambda l: abs(lag_corrs[l]))
                leads.append({
                    "from_market": a, "to_market": b,
                    "best_lag": best_lag, "corr": lag_corrs[best_lag],
                    "direction": ("%s flow leads %s price by %d bar(s)"
                                  % (a, b, best_lag)) if best_lag > 0
                                 else ("%s flow and %s price move together"
                                       % (a, b)),
                })
    leads.sort(key=lambda d: abs(d["corr"]), reverse=True)
    return {"matrix": matrix, "leads": leads}


def correlation_in_currency(flows, prices, fx_rate, base_currency="USD"):
    """Recompute a flow/return correlation with prices in another currency.

    ``fx_rate``: per-bar price of one unit of the price currency in
    ``base_currency`` (e.g. EURUSD closes to re-denominate USD prices
    into EUR). Prices are divided by the FX series first, then the
    lag-0 flow/return correlation is returned, so a pattern can be
    checked in EUR, JPY, ... terms instead of only USD terms.
    """
    if len(fx_rate) != len(prices):
        n = min(len(fx_rate), len(prices))
        fx_rate, prices = fx_rate[:n], prices[:n]
    redenom = [p / f if p and f else None
               for p, f in zip(prices, fx_rate)]
    return _pearson(flows, returns(redenom))


def currency_robustness(flows_by_market, prices_by_market,
                        fx_by_currency, bases=("USD", "EUR", "JPY")):
    """Flag cross-market correlations that only hold in USD terms.

    ``fx_by_currency``: {currency: per-bar FX series giving the price
    of 1 unit of the *price* currency in that currency} -- e.g. for
    USD-denominated prices, EURUSD closes (USD per EUR is the inverse;
    pass the series that converts USD prices into the base currency).
    For each ordered market pair, compute the lag-0 flow/return
    correlation in each base currency. A pair is flagged
    ``"usd_only": True`` when |corr| in USD is >= 0.3 but in every
    other tested base it is < 0.3 (or flips sign): the pattern does
    not survive re-denomination and must not be presented as universal.
    """
    out = []
    markets = sorted(set(flows_by_market) & set(prices_by_market))
    for a in markets:
        for b in markets:
            if a == b:
                continue
            per_base = {}
            for base in bases:
                if base == "USD":
                    per_base["USD"] = _pearson(flows_by_market[a],
                                               returns(prices_by_market[b]))
                elif base in fx_by_currency:
                    per_base[base] = correlation_in_currency(
                        flows_by_market[a], prices_by_market[b],
                        fx_by_currency[base], base)
            usd = abs(per_base.get("USD", 0.0))
            others = [abs(v) for k, v in per_base.items() if k != "USD"]
            usd_only = bool(usd >= 0.3 and others and max(others) < 0.3)
            out.append({"from_market": a, "to_market": b,
                        "corr_by_currency": per_base,
                        "usd_only": usd_only})
    out.sort(key=lambda d: abs(d["corr_by_currency"].get("USD", 0.0)),
             reverse=True)
    return out


# ---------------------------------------------------------------------------
# Risk-on / risk-off
# ---------------------------------------------------------------------------

def risk_on_off(flows_by_market):
    """Risk-on / risk-off regime score from the flow map.

    Score = (risk-on net flow - risk-off net flow) / total |net flow|,
    in [-1, 1]. Risk-on legs: equities, crypto, commodities, AUD/CAD
    currency proxies. Risk-off legs: bonds, gold, dollar, yen.
    USD is one risk-off leg among several (bonds, gold, yen, CHF via
    currency strength) -- it gets no special status. Neutral-risk
    markets (euro proxy) are excluded from both legs.
    Label: >= 0.3 "risk-on", <= -0.3 "risk-off", else "neutral".
    """
    fmap = flow_map(flows_by_market)
    nets = {m: d["net_flow"] for m, d in fmap["markets"].items()}
    on = sum(nets.get(m, 0.0) for m in RISK_ON_MARKETS)
    off = sum(nets.get(m, 0.0) for m in RISK_OFF_MARKETS)
    total = sum(abs(v) for v in nets.values()) or 1.0
    score = (on - off) / total
    score = max(-1.0, min(1.0, score))
    label = "risk-on" if score >= 0.3 else ("risk-off" if score <= -0.3
                                            else "neutral")
    return {"score": score, "label": label,
            "risk_on_flow": on, "risk_off_flow": off,
            "gainers": fmap["gainers"], "losers": fmap["losers"]}


# ---------------------------------------------------------------------------
# Currencies: strength index, pair flows, cross-currency flows
# ---------------------------------------------------------------------------

def _split_pair(pair):
    """Split an FX pair code into (base, quote): 'EURUSD', 'EUR/USD',
    'EUR_USD' -> ('EUR', 'USD'). Returns None if unparseable."""
    code = pair.replace("/", "").replace("_", "").replace("-", "").upper()
    if len(code) == 6 and code[:3].isalpha() and code[3:].isalpha():
        return code[:3], code[3:]
    return None


def currency_strength_index(fx_prices, window=None):
    """Per-currency strength score from forex pair prices.

    ``fx_prices``: {pair: [per-bar close, ...]} where pair is a 6-letter
    code (e.g. "EURUSD" = EUR per USD-quoted... precisely: the price of
    1 unit of the base currency in quote currency). Each currency's
    score is its average log-return against *all other* currencies in
    the window: a pair's return adds to the base currency and subtracts
    from the quote currency. Scores are mean log-returns per bar, so a
    currency strengthening against everything scores highest.
    Returns {"scores": {ccy: score}, "ranked": [ccy, ...] strongest
    first, "window": n_bars}. Currencies appearing in no pair are
    omitted. Zero-volume FX data is fine: this uses price moves only.
    """
    scores, counts = {}, {}
    for pair, prices in fx_prices.items():
        split = _split_pair(pair)
        if not split or len(prices) < 2:
            continue
        base, quote = split
        series = prices[-window:] if window else prices
        rets = log_returns(series)
        avg = _mean(rets[1:])  # skip the artificial first 0.0
        for ccy, signed in ((base, avg), (quote, -avg)):
            scores[ccy] = scores.get(ccy, 0.0) + signed
            counts[ccy] = counts.get(ccy, 0) + 1
    out = {c: scores[c] / counts[c] for c in scores}
    ranked = sorted(out, key=lambda c: out[c], reverse=True)
    n = max((len(p[-window:] if window else p) for p in fx_prices.values()),
            default=0)
    return {"scores": out, "ranked": ranked, "window": n}


def currency_pair_flows(fx_prices):
    """Per-pair flow direction from FX price moves (no volume exists
    for FX pairs on any free source used here, so flow is the signed
    move, not money flow). Returns {pair: {"net_move", "direction"}}
    where net_move is the total log-return over the series and
    direction is +1/-1/0 for base strengthening/weakening/flat."""
    out = {}
    for pair, prices in fx_prices.items():
        if len(prices) < 2 or not prices[0]:
            out[pair] = {"net_move": 0.0, "direction": 0}
            continue
        net = math.log(prices[-1] / prices[0]) if prices[-1] > 0 else 0.0
        out[pair] = {"net_move": net,
                     "direction": 1 if net > 0 else (-1 if net < 0 else 0)}
    return out


def cross_currency_flow(flows_by_market, currency_strength=None):
    """Represent each rotation with both its legs.

    Takes a flow map (asset leg) and, when available, the currency
    strength index (currency leg) and returns rotations as
    (source market + source currency) -> (destination market +
    destination currency) with magnitude. The currency leg of a market
    is its MARKET_PROXIES denomination; the strength score is attached
    so a rotation can be read as e.g. "EUR bonds -> USD equities while
    EUR weakens / USD strengthens". When no currency strength is
    given, currency legs still come from MARKET_PROXIES.
    """
    fmap = flow_map(flows_by_market)
    strength = (currency_strength or {}).get("scores", {})
    out = []
    for rot in fmap["rotations"]:
        src_cur = rot["from_currency"]
        dst_cur = rot["to_currency"]
        out.append({
            "from_market": rot["from_market"],
            "from_currency": src_cur,
            "from_currency_strength": strength.get(src_cur),
            "to_market": rot["to_market"],
            "to_currency": dst_cur,
            "to_currency_strength": strength.get(dst_cur),
            "magnitude": rot["magnitude"],
            "label": ("%s (%s) -> %s (%s)"
                      % (rot["from_market"], src_cur,
                         rot["to_market"], dst_cur)),
        })
    return {"rotations": out, "gainers": fmap["gainers"],
            "losers": fmap["losers"]}


# ---------------------------------------------------------------------------
# Flow signals (strategy-framework interface)
# ---------------------------------------------------------------------------

def flow_signals(flows_by_market, prices, threshold=0.5, asset=None,
                 lead_map=None, lookback=5):
    """Per-bar desired positions (+1/-1/0) for a traded asset, from flows.

    ``flows_by_market``: {market: [per-bar flow]}. ``prices``: the
    traded asset's per-bar closes (same alignment). ``asset``: the
    market key whose own flow drives the signal (default: the first
    key of flows_by_market). ``threshold``: |z-score| of the rolling
    flow (over ``lookback`` bars) needed to take a position.
    ``lead_map``: optional list of {"from_market", "corr"} entries from
    ``cross_market_correlations()["leads"]`` -- a leading market whose
    flow correlates with this asset's returns contributes its flow
    z-score weighted by corr (e.g. dollar inflows leading crypto
    prices down give a crypto short signal).

    Sustained inflows into the asset's market = upward pressure (+1);
    sustained outflows = downward pressure (-1); otherwise 0.
    Returns a list the same length as ``prices``.
    """
    if not prices:
        return []
    keys = list(flows_by_market)
    asset = asset or (keys[0] if keys else None)
    own = flows_by_market.get(asset, [0.0] * len(prices))
    own_z = flow_zscore(own, window=lookback)
    combined = list(own_z)
    if lead_map:
        for lead in lead_map:
            src = lead.get("from_market")
            corr = lead.get("corr", 0.0)
            if src in flows_by_market and src != asset and abs(corr) >= 0.3:
                src_z = flow_zscore(flows_by_market[src], window=lookback)
                for i in range(len(combined)):
                    if i < len(src_z):
                        combined[i] += corr * src_z[i]
    signals = []
    for z in combined[:len(prices)]:
        if z > threshold:
            signals.append(1)
        elif z < -threshold:
            signals.append(-1)
        else:
            signals.append(0)
    signals += [0] * (len(prices) - len(signals))
    return signals


def flow_momentum(threshold=0.5, lookback=5, asset=None):
    """Factory: long/short from the traded asset's own market flow.

    Returns ``generate_signals(ohlc)`` in the strategies.py interface:
    ``ohlc`` is a dict with "close" plus a "flows" entry
    ({market: [per-bar flow]}) and optional "flow_asset". The built
    function carries ``.factory`` / ``.params`` tags like every other
    strategies.py strategy, so the validation gate can perturb its
    parameters and the trials record can name it.
    """
    def generate_signals(ohlc):
        flows_d = ohlc.get("flows") or {}
        closes = ohlc.get("close") or []
        if not flows_d or not closes:
            return [0] * len(closes)
        return flow_signals(flows_d, closes, threshold=threshold,
                            asset=asset or ohlc.get("flow_asset"),
                            lookback=lookback)

    generate_signals.factory = "flow_momentum"
    generate_signals.params = {"threshold": threshold,
                               "lookback": lookback, "asset": asset}
    return generate_signals


def flow_leader(threshold=0.5, lookback=5, asset=None):
    """Factory: long/short from leading cross-market flows.

    Same interface as ``flow_momentum``; ``ohlc`` may also carry a
    "lead_map" (entries from ``cross_market_correlations()["leads"]``)
    so a leading market's flow drives the signal -- e.g. dollar
    inflows leading crypto prices down give a crypto short signal.
    """
    def generate_signals(ohlc):
        flows_d = ohlc.get("flows") or {}
        closes = ohlc.get("close") or []
        if not flows_d or not closes:
            return [0] * len(closes)
        return flow_signals(flows_d, closes, threshold=threshold,
                            asset=asset or ohlc.get("flow_asset"),
                            lead_map=ohlc.get("lead_map"),
                            lookback=lookback)

    generate_signals.factory = "flow_leader"
    generate_signals.params = {"threshold": threshold,
                               "lookback": lookback, "asset": asset}
    return generate_signals


def register_flow_strategies(registry):
    """Register flow strategies with the shared strategy framework.

    The ``botlib/strategies.py`` REGISTRY maps name -> factory, and
    ``make_strategy(name, **params)`` builds a strategy; this helper
    follows that exact pattern and registers two factories:

    * "flow_momentum": long/short from the traded asset's own market
      flow (needs ``ohlc`` plus a ``flows`` entry; see
      ``flow_momentum``).
    * "flow_leader": long/short from leading cross-market flows (see
      ``flow_leader``).

    ``registry`` may be the strategies.py REGISTRY dict, any dict, or
    an object with a ``register(name, fn)`` method. When strategies.py
    does not exist yet, call ``register_flow_strategies({})`` and merge
    the returned dict into REGISTRY once it exists -- the module never
    blocks on it. Returns the dict of registered factories.
    """
    strategies = {"flow_momentum": flow_momentum,
                  "flow_leader": flow_leader}
    if hasattr(registry, "register"):
        for name, fn in strategies.items():
            registry.register(name, fn)
    elif isinstance(registry, dict):
        registry.update(strategies)
    return strategies


# ---------------------------------------------------------------------------
# Liquidity pools (DEX-first, CEX where measurable)
# ---------------------------------------------------------------------------

def pool_flow(pool_snapshots):
    """Per-pool TVL inflow/outflow from a time series of snapshots.

    ``pool_snapshots``: list of dicts {ts, pool, dex, chain, token0,
    token1, tvl_usd, volume_usd}. Pools are identified by ("pool",
    "dex", "chain"). For each pool: TVL change first -> last snapshot
    (absolute $ and %), total volume over the window, first/last TVL.
    Returns {"pools": [per-pool dicts ranked by |tvl_change_usd|],
    "fastest_growing": [...ranked by tvl_change_pct, TVL > 0...],
    "fastest_shrinking": [...], "total_tvl_change_usd": ...,
    "total_volume_usd": ...}. A pool whose TVL doubles ranks above one
    shrinking, in both absolute and percentage terms.
    """
    by_pool = {}
    for snap in pool_snapshots:
        key = (snap.get("pool"), snap.get("dex"), snap.get("chain"))
        by_pool.setdefault(key, []).append(snap)
    pools = []
    for (pool, dex, chain), snaps in by_pool.items():
        snaps = sorted(snaps, key=lambda s: s.get("ts", 0))
        first_tvl = snaps[0].get("tvl_usd") or 0.0
        last_tvl = snaps[-1].get("tvl_usd") or 0.0
        change = last_tvl - first_tvl
        pct = (change / first_tvl) if first_tvl else 0.0
        pools.append({
            "pool": pool, "dex": dex, "chain": chain,
            "token0": snaps[-1].get("token0"),
            "token1": snaps[-1].get("token1"),
            "tvl_first_usd": first_tvl, "tvl_last_usd": last_tvl,
            "tvl_change_usd": change, "tvl_change_pct": pct,
            "volume_usd": sum((s.get("volume_usd") or 0.0) for s in snaps),
            "n_snapshots": len(snaps),
        })
    by_abs = sorted(pools, key=lambda p: abs(p["tvl_change_usd"]),
                    reverse=True)
    growing = sorted([p for p in pools if p["tvl_change_usd"] > 0],
                     key=lambda p: p["tvl_change_pct"], reverse=True)
    shrinking = sorted([p for p in pools if p["tvl_change_usd"] < 0],
                       key=lambda p: p["tvl_change_pct"])
    return {
        "pools": by_abs,
        "fastest_growing": growing,
        "fastest_shrinking": shrinking,
        "total_tvl_change_usd": sum(p["tvl_change_usd"] for p in pools),
        "total_volume_usd": sum(p["volume_usd"] for p in pools),
    }


def chain_rollup(pool_snapshots=None, dex_snapshots=None):
    """Aggregate TVL and flows per chain (chain rotation).

    Accepts either per-pool snapshots (as in ``pool_flow``) or
    per-DEX snapshots [{dex, chain, tvl_usd, ...}]. Returns
    {"chains": [{chain, tvl_usd, tvl_change_usd, n_dexes/n_pools,
    dexes}], "ranked": [chain names by TVL desc]}. Money moving
    between chains (e.g. Ethereum -> Solana) shows up here as one
    chain's TVL/flow rising while another's falls.
    """
    chains = {}
    if pool_snapshots:
        res = pool_flow(pool_snapshots)
        for p in res["pools"]:
            c = chains.setdefault(p["chain"] or "unknown",
                                  {"chain": p["chain"] or "unknown",
                                   "tvl_usd": 0.0, "tvl_change_usd": 0.0,
                                   "n_pools": 0, "dexes": set()})
            c["tvl_usd"] += p["tvl_last_usd"]
            c["tvl_change_usd"] += p["tvl_change_usd"]
            c["n_pools"] += 1
            c["dexes"].add(p["dex"])
    if dex_snapshots:
        for d in dex_snapshots:
            c = chains.setdefault(d.get("chain") or "unknown",
                                  {"chain": d.get("chain") or "unknown",
                                   "tvl_usd": 0.0, "tvl_change_usd": 0.0,
                                   "n_pools": 0, "dexes": set()})
            c["tvl_usd"] += d.get("tvl_usd") or 0.0
            c["tvl_change_usd"] += d.get("tvl_change_usd") or 0.0
            c["dexes"].add(d.get("dex"))
    out = []
    for c in chains.values():
        out.append({"chain": c["chain"], "tvl_usd": c["tvl_usd"],
                    "tvl_change_usd": c["tvl_change_usd"],
                    "n_pools": c["n_pools"],
                    "dexes": sorted(d for d in c["dexes"] if d)})
    out.sort(key=lambda c: c["tvl_usd"], reverse=True)
    return {"chains": out, "ranked": [c["chain"] for c in out]}


def pool_flow_signal(pool_flows, token, threshold=0.05, price_change=None):
    """Per-token flow signal from pool liquidity (+1/-1/0).

    ``pool_flows``: the return value of ``pool_flow`` (or a list of its
    per-pool dicts). ``token``: token symbol (matches token0/token1).
    ``threshold``: minimum |TVL % change| to count as a signal.
    ``price_change``: the token's price change over the same window
    (fraction, e.g. 0.01 = +1%); when given, the classic signal is
    liquidity rising while price is flat/down (+1: money is arriving
    before price has caught up) and pools draining (-1). When no price
    is given, the signal is purely flow direction.
    Returns {"token": ..., "signal": +1/-1/0, "tvl_change_pct": ...,
    "tvl_change_usd": ..., "pools": n}. Window-level when only daily
    snapshots exist; per-bar when fed per-bar snapshots.
    """
    pools = pool_flows.get("pools") if isinstance(pool_flows, dict) \
        else pool_flows
    matched = [p for p in (pools or [])
               if token in (p.get("token0"), p.get("token1"))]
    if not matched:
        return {"token": token, "signal": 0, "tvl_change_pct": 0.0,
                "tvl_change_usd": 0.0, "pools": 0}
    total_first = sum(p["tvl_first_usd"] for p in matched)
    total_change = sum(p["tvl_change_usd"] for p in matched)
    pct = (total_change / total_first) if total_first else 0.0
    if pct > threshold and (price_change is None or price_change <= 0.02):
        sig = 1
    elif pct < -threshold:
        sig = -1
    else:
        sig = 0
    return {"token": token, "signal": sig, "tvl_change_pct": pct,
            "tvl_change_usd": total_change, "pools": len(matched)}


# ---------------------------------------------------------------------------
# Free public data fetchers (no credential, no signup, no payment)
# ---------------------------------------------------------------------------

_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=%s"
_LLAMA_PROTOCOLS = "https://api.llama.fi/protocols"
_LLAMA_TVL = "https://api.llama.fi/tvl/%s"
_FRANKFURTER = "https://api.frankfurter.app/latest?from=%s"


def _http_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def fetch_free_daily(symbol, range="3mo", interval="1d", base_url=None):
    """Daily OHLCV for an index/ETF proxy from Yahoo Finance chart JSON.

    Free, no credential/signup/payment. Verified working from
    cios-worker-1 (2026-11-28). Returns {"symbol", "dates", "open",
    "high", "low", "close", "volume"} or {"error": reason} when the
    endpoint is unreachable or the symbol is unknown. FX pairs and
    indices return volume entries of 0/None -- callers must not treat
    that as money flow.
    """
    url = (base_url or _YAHOO) % (urllib.parse.quote(symbol, safe=""),
                                  range, interval) if base_url is None \
        else base_url % (urllib.parse.quote(symbol, safe=""), range, interval)
    try:
        js = _http_json(url)
        res = js["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        import datetime
        dates = [datetime.datetime.fromtimestamp(
            t, datetime.timezone.utc).strftime("%Y-%m-%d")
            for t in res["timestamp"]]
        return {"symbol": symbol, "dates": dates,
                "open": q.get("open"), "high": q.get("high"),
                "low": q.get("low"), "close": q.get("close"),
                "volume": q.get("volume")}
    except Exception as exc:  # noqa: BLE001 -- graceful failure is the API
        return {"error": "fetch_free_daily(%s) failed: %s" % (symbol, exc)}


def fetch_free_pool_data(base_url=None, top_n=25):
    """Free DEX/CEX TVL snapshot from DeFiLlama (no key, no signup).

    Pulls https://api.llama.fi/protocols (covers hundreds of DEXs and
    chains, plus CEX protocols such as "Binance CEX"), filters to
    Dexes + CEX entries, and returns {"as_of", "dexes": [...],
    "cexs": [...], "chains": {...rollup...}, "total_tvl_usd": ...}.
    Each dex entry: {dex, chains, tvl_usd, change_1d_pct,
    change_7d_pct}. The per-chain roll-up aggregates TVL by chain so
    chain rotation is visible. Returns {"error": reason} (plus empty
    lists) when the endpoint is unreachable -- never raises.
    Historical per-protocol TVL (for pool_flow time series) is
    available at /v2/historicalChainTvl/<slug>; this snapshot fetcher
    deliberately stays light (one call) and documents that the
    historical endpoint is the next step for a daily pool-flow series.
    """
    url = base_url or _LLAMA_PROTOCOLS
    try:
        protocols = _http_json(url, timeout=60)
    except Exception as exc:  # noqa: BLE001
        return {"error": "fetch_free_pool_data failed: %s" % exc,
                "dexes": [], "cexs": [], "chains": {}, "total_tvl_usd": 0.0}
    dexes, cexs = [], []
    for p in protocols:
        cat = (p.get("category") or "")
        entry = {"dex": p.get("name"), "slug": p.get("slug"),
                 "chains": p.get("chains") or [],
                 "tvl_usd": p.get("tvl") or 0.0,
                 "change_1d_pct": p.get("change_1d"),
                 "change_7d_pct": p.get("change_7d")}
        if cat in ("Dexes", "Dexs"):
            dexes.append(entry)
        elif "CEX" in (p.get("name") or "") or cat == "CEX":
            cexs.append(entry)
    dexes.sort(key=lambda d: d["tvl_usd"], reverse=True)
    cexs.sort(key=lambda d: d["tvl_usd"], reverse=True)
    # Per-chain roll-up from chainTvls (the per-chain split of each
    # protocol's TVL). Summing a protocol's full TVL into every chain
    # in its "chains" list would double-count it once per chain, so
    # chainTvls is the only correct source; the chains list is kept
    # only as the protocol's deployment footprint.
    chains = {}
    for p in protocols:
        if (p.get("category") or "") not in ("Dexes", "Dexs"):
            continue
        for ch, val in (p.get("chainTvls") or {}).items():
            if val:
                chains[ch] = chains.get(ch, 0.0) + float(val)
    chains = dict(sorted(chains.items(), key=lambda kv: kv[1],
                         reverse=True))
    return {"as_of": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "dexes": dexes[:top_n], "n_dexes_total": len(dexes),
            "cexs": cexs[:top_n], "n_cexs_total": len(cexs),
            "chains": chains,
            "total_tvl_usd": sum(d["tvl_usd"] for d in dexes)}


def fetch_free_fx(base="EUR", base_url=None):
    """Free daily FX reference rates from Frankfurter/ECB (no key).

    Returns {"base", "date", "rates": {ccy: rate}} or
    {"error": reason}. Rates are units of currency per 1 ``base``
    (default EUR). Use to build currency-strength series when Yahoo
    FX closes are unavailable; note ECB publishes no CNH (CNY is the
    proxy) and no crypto.
    """
    url = (base_url or _FRANKFURTER) % base if base_url is None \
        else base_url % base
    try:
        js = _http_json(url)
        return {"base": js.get("base", base), "date": js.get("date"),
                "rates": js.get("rates", {})}
    except Exception as exc:  # noqa: BLE001
        return {"error": "fetch_free_fx(%s) failed: %s" % (base, exc)}


def fetch_kraken_daily_ohlc(pair, interval=1440, count=720):
    """Daily (or `interval`-minute) OHLCV from the Kraken public API.

    Free, no credential. The on-disk 5m CSVs only span ~14 days, so
    this is the primary source for long crypto series; the on-disk
    files remain the fallback. Returns an ohlc dict like
    ``load_kraken_ohlc`` ({ts, open, high, low, close, volume, pair})
    or {"error": ...}.
    """
    url = ("https://api.kraken.com/0/public/OHLC?pair=%s&interval=%d"
           % (urllib.parse.quote(pair, safe=""), interval))
    try:
        js = _http_json(url, timeout=30)
        if js.get("error"):
            return {"error": "kraken OHLC error for %s: %s"
                    % (pair, js["error"])}
        rows = next(iter(js["result"].values()))
        out = {"ts": [], "open": [], "high": [], "low": [], "close": [],
               "volume": [], "pair": pair}
        for r in rows:
            out["ts"].append(int(r[0]))
            out["open"].append(float(r[1]))
            out["high"].append(float(r[2]))
            out["low"].append(float(r[3]))
            out["close"].append(float(r[4]))
            out["volume"].append(float(r[6]))
        return out
    except Exception as exc:  # noqa: BLE001
        return {"error": "fetch_kraken_daily_ohlc(%s) failed: %s"
                % (pair, exc)}


# ---------------------------------------------------------------------------
# On-disk Kraken OHLC
# ---------------------------------------------------------------------------

def load_kraken_ohlc(pair, interval=5, data_dir="/root/cios/data/ohlc"):
    """Load a Kraken OHLC CSV (columns ts,open,high,low,close,vwap,
    volume,count) into an ohlc dict. Returns {"error": ...} if the file
    is missing. 52 pairs x 5m/15m already on disk (2026-11-14..28)."""
    path = os.path.join(data_dir, "%s_%d.csv" % (pair, interval))
    if not os.path.exists(path):
        return {"error": "no OHLC file: %s" % path}
    rows = {"ts": [], "open": [], "high": [], "low": [], "close": [],
            "volume": []}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            try:
                rows["ts"].append(int(row["ts"]))
                rows["open"].append(float(row["open"]))
                rows["high"].append(float(row["high"]))
                rows["low"].append(float(row["low"]))
                rows["close"].append(float(row["close"]))
                rows["volume"].append(float(row["volume"]))
            except (KeyError, TypeError, ValueError):
                continue
    rows["pair"] = pair
    return rows


def aggregate_to_daily(ohlc):
    """Aggregate intraday bars to daily OHLCV (by UTC day)."""
    import datetime
    days = {}
    for ts, o, h, l, c, v in zip(ohlc["ts"], ohlc["open"], ohlc["high"],
                                ohlc["low"], ohlc["close"], ohlc["volume"]):
        day = datetime.datetime.fromtimestamp(
            ts, datetime.timezone.utc).strftime("%Y-%m-%d")
        d = days.setdefault(day, {"open": o, "high": h, "low": l,
                                  "close": c, "volume": 0.0})
        d["high"] = max(d["high"], h)
        d["low"] = min(d["low"], l)
        d["close"] = c
        d["volume"] += v
    out = {"dates": sorted(days), "open": [], "high": [], "low": [],
           "close": [], "volume": []}
    for day in out["dates"]:
        d = days[day]
        for k in ("open", "high", "low", "close", "volume"):
            out[k].append(d[k])
    return out
