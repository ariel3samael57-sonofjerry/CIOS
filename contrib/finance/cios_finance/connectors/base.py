"""Connector protocol shared by every venue."""

from __future__ import annotations

from typing import Any, Dict, List, Protocol

import pandas as pd

OHLCV_COLUMNS = ["timestamp", "open", "high", "low", "close", "volume"]


class MarketData(Protocol):
    name: str

    def fetch_ohlcv(self, symbol: str, timeframe: str = "15m", limit: int = 100) -> pd.DataFrame: ...

    def fetch_ticker(self, symbol: str) -> Dict[str, Any]: ...

    def fetch_order_book(self, symbol: str, depth: int = 10) -> Dict[str, List[List[float]]]: ...


def to_frame(rows) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=OHLCV_COLUMNS)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    return df
