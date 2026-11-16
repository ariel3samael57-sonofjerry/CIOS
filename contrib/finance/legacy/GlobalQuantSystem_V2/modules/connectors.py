import ccxt.async_support as ccxt
import MetaTrader5 as mt5
import pandas as pd
import asyncio
import os

class AsyncExchangeConnector:
    def __init__(self):
        self.binance = ccxt.binance({
            'apiKey': os.getenv('BINANCE_KEY'),
            'secret': os.getenv('BINANCE_SECRET'),
            'enableRateLimit': True
        })
        
    async def get_top_500_universe(self):
        """Dynamic Discovery of the 500 most liquid assets globally"""
        try:
            tickers = await self.binance.fetch_tickers()
            # Sort by 24h Volume (QuoteVolume)
            sorted_t = sorted(tickers.values(), 
                             key=lambda x: x.get('quoteVolume', 0) if x.get('quoteVolume') else 0, 
                             reverse=True)
            crypto_top = [t['symbol'] for t in sorted_t[:400] if '/USDT' in t['symbol']]
            
            # Add MT5 Forex/Commodities
            if not mt5.initialize():
                forex_top = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]
            else:
                symbols = mt5.symbols_get()
                forex_top = [s.name for s in symbols[:100]]
                
            return crypto_top + forex_top
        except Exception as e:
            print(f"Universe Error: {e}")
            return ["BTC/USDT", "ETH/USDT", "EURUSD"]

    async def fetch_ohlcv_async(self, symbol):
        """Asynchronous data fetching to prevent bottlenecks"""
        try:
            if "/" in symbol: # Crypto
                data = await self.binance.fetch_ohlcv(symbol, timeframe='1h', limit=100)
                df = pd.DataFrame(data, columns=['ts', 'open', 'high', 'low', 'close', 'vol'])
                return df
            else: # Forex MT5
                loop = asyncio.get_event_loop()
                rates = await loop.run_in_executor(None, mt5.copy_rates_from_pos, symbol, mt5.TIMEFRAME_H1, 0, 100)
                df = pd.DataFrame(rates)
                df.rename(columns={'time': 'ts'}, inplace=True)
                return df
        except:
            return None

    async def close(self):
        await self.binance.close()
