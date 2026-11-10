"""Deterministic offline market for paper runs and tests (no network)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .base import OHLCV_COLUMNS

_TF_MS = {"1m": 60_000, "5m": 300_000, "10m": 600_000, "15m": 900_000, "1h": 3_600_000}


class SyntheticMarket:
    name = "synthetic"

    def __init__(self, seed: int = 7, start: float = 100.0, drift: float = 0.0005, vol: float = 0.004):
        self.seed, self.start, self.drift, self.vol = seed, start, drift, vol


    def fetch_ohlcv(self, symbol: str, timeframe: str = "15m", limit: int = 200) -> pd.DataFrame:
        rng = np.random.default_rng(self.seed + sum(map(ord, symbol + timeframe)))
        rets = rng.normal(self.drift, self.vol, limit)
        close = self.start * np.exp(np.cumsum(rets))
        open_ = np.concatenate([[self.start], close[:-1]])
        spread = np.abs(rng.normal(0, self.vol / 2, limit)) * close
        high = np.maximum(open_, close) + spread
        low = np.minimum(open_, close) - spread
        vol = rng.uniform(5, 50, limit)
        step = _TF_MS.get(timeframe, 900_000)
        ts = pd.to_datetime(np.arange(limit) * step + 1_700_000_000_000, unit="ms", utc=True)
        return pd.DataFrame(dict(zip(OHLCV_COLUMNS, [ts, open_, high, low, close, vol])))

    def fetch_ticker(self, symbol: str) -> dict:
        last = float(self.fetch_ohlcv(symbol, "1m", 50)["close"].iloc[-1])
        return {"symbol": symbol, "bid": last * 0.9998, "ask": last * 1.0002, "last": last}

    def fetch_order_book(self, symbol: str, depth: int = 10) -> dict:
        t = self.fetch_ticker(symbol)
        rng = np.random.default_rng(self.seed + sum(map(ord, symbol)))
        bids = [[t["bid"] * (1 - 0.0005 * i), float(rng.uniform(0.5, 3))] for i in range(depth)]
        asks = [[t["ask"] * (1 + 0.0005 * i), float(rng.uniform(0.5, 3))] for i in range(depth)]
        return {"bids": bids, "asks": asks}
