"""MetaTrader 5 market data (GQS V1/V2 connectors, forex_com_ai_trade_bot.py).

``MetaTrader5`` only installs on Windows with a running terminal. Login
comes from MT5_LOGIN / MT5_PASSWORD / MT5_SERVER. Read-only: order_send is
intentionally not wrapped here.
"""

from __future__ import annotations

import os

import pandas as pd

_TF = {"1m": "TIMEFRAME_M1", "5m": "TIMEFRAME_M5", "15m": "TIMEFRAME_M15", "1h": "TIMEFRAME_H1"}


class MT5Market:
    name = "mt5"

    def __init__(self):
        import MetaTrader5 as mt5  # lazy, Windows only

        self.mt5 = mt5
        login = os.environ.get("MT5_LOGIN")
        kwargs = {}
        if login:
            kwargs = {"login": int(login), "password": os.environ.get("MT5_PASSWORD", ""),
                      "server": os.environ.get("MT5_SERVER", "")}
        if not mt5.initialize(**kwargs):
            raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")

    def symbols(self, n: int = 100) -> list[str]:
        return [s.name for s in (self.mt5.symbols_get() or [])[:n]]

    def fetch_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 100) -> pd.DataFrame:
        tf = getattr(self.mt5, _TF.get(timeframe, "TIMEFRAME_H1"))
        df = pd.DataFrame(self.mt5.copy_rates_from_pos(symbol, tf, 0, limit))
        df = df.rename(columns={"time": "timestamp", "tick_volume": "volume"})
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)
        return df[["timestamp", "open", "high", "low", "close", "volume"]]

    def fetch_ticker(self, symbol: str) -> dict:
        t = self.mt5.symbol_info_tick(symbol)
        return {"symbol": symbol, "bid": t.bid, "ask": t.ask, "last": t.last}
