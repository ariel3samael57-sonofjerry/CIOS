import ccxt
import MetaTrader5 as mt5
import os
import pandas as pd

class ExchangeConnector:
    def __init__(self):
        self.binance = ccxt.binance()
        if not mt5.initialize():
            print("MT5 Not Found")

    def get_top_500_universe(self):
        """Scans markets to find the 500 most active assets."""
        universe = []
        try:
            tickers = self.binance.fetch_tickers()
            sorted_t = sorted(tickers.values(), key=lambda x: x.get('quoteVolume', 0), reverse=True)
            universe += [t['symbol'] for t in sorted_t[:400] if '/USDT' in t['symbol']]
            
            mt5_symbols = [s.name for s in mt5.symbols_get()[:100]]
            universe += mt5_symbols
        except:
            universe = ["BTC/USDT", "ETH/USDT", "EURUSD", "GOLD"]
        return universe

    def fetch_ohlcv(self, symbol):
        if "/" in symbol:
            data = self.binance.fetch_ohlcv(symbol, '1h', limit=100)
            return pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        else:
            rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 0, 100)
            df = pd.DataFrame(rates)
            return df
