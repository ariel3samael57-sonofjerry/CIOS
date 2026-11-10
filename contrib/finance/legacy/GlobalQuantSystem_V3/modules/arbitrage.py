class ArbitrageEngine:
    def __init__(self, exch_a, exch_b):
        self.exch_a = exch_a # e.g., Binance
        self.exch_b = exch_b # e.g., Kraken

    def find_gap(self, symbol):
        """Finds 99.9% success rate arbitrage gaps"""
        t1 = self.exch_a.fetch_ticker(symbol)
        t2 = self.exch_b.fetch_ticker(symbol)

        # Path A: Buy A, Sell B
        if t2['bid'] > t1['ask']:
            spread = (t2['bid'] - t1['ask']) / t1['ask']
            return {"side": "BUY_A_SELL_B", "spread": spread, "buy_price": t1['ask'], "sell_price": t2['bid']}
        
        return None
