"""ccxt venues (Binance, Kraken, ...).

Merges GQS V1 ``ExchangeConnector`` (sync ccxt.binance, top-N universe),
GQS V2 ``AsyncExchangeConnector`` (ccxt.async_support), the V3/V4 mains
(binance + kraken from B_KEY/B_SECRET/K_KEY/K_SECRET) and
``kraken_ai_bot.KrakenAIBot`` (USD/USDT spot pair discovery, sandbox).

Keys come from the environment only. Trading methods are not exposed here;
orders go through ``execution`` and a live order manager.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import pandas as pd

from .base import to_frame

# Canonical env names first, legacy aliases after (see .env.example).
KEY_ENV = {
    "binance": (("BINANCE_API_KEY", "BINANCE_KEY", "B_KEY"),
                ("BINANCE_API_SECRET", "BINANCE_SECRET", "BINANCE_SECRET_KEY", "B_SECRET")),
    "kraken": (("KRAKEN_API_KEY", "KRAKEN_KEY", "K_KEY"),
               ("KRAKEN_API_SECRET", "KRAKEN_SECRET", "KRAKEN_SECRET_KEY", "K_SECRET")),
}


def _first_env(names) -> Optional[str]:
    for n in names:
        v = os.environ.get(n)
        if v:
            return v
    return None


def credentials(venue: str) -> Dict[str, str]:
    keys, secrets = KEY_ENV.get(venue, ((), ()))
    k, s = _first_env(keys), _first_env(secrets)
    return {"apiKey": k, "secret": s} if k and s else {}


class CcxtExchange:
    def __init__(self, venue: str = "kraken", authenticated: bool = False, sandbox: bool = False,
                 async_mode: bool = False):
        if async_mode:
            import ccxt.async_support as ccxt_mod  # lazy
        else:
            import ccxt as ccxt_mod  # lazy
        params: Dict[str, Any] = {"enableRateLimit": True}
        if authenticated:
            params.update(credentials(venue))
        self.name = venue
        self.client = getattr(ccxt_mod, venue)(params)
        if sandbox:
            self.client.set_sandbox_mode(True)

    def fetch_ohlcv(self, symbol: str, timeframe: str = "15m", limit: int = 100) -> pd.DataFrame:
        return to_frame(self.client.fetch_ohlcv(symbol, timeframe, limit=limit))

    def fetch_ticker(self, symbol: str) -> Dict[str, Any]:
        return self.client.fetch_ticker(symbol)

    def fetch_order_book(self, symbol: str, depth: int = 10):
        return self.client.fetch_order_book(symbol, limit=depth)

    def spot_pairs(self, quotes=("/USD", "/USDT")) -> List[str]:
        markets = self.client.load_markets()
        return [s for s, m in markets.items() if m.get("spot") and s.endswith(tuple(quotes))]

    def top_by_volume(self, n: int = 400, quote: str = "/USDT") -> List[str]:
        tickers = self.client.fetch_tickers()
        ranked = sorted(tickers.values(), key=lambda t: t.get("quoteVolume") or 0, reverse=True)
        return [t["symbol"] for t in ranked if quote in t["symbol"]][:n]
