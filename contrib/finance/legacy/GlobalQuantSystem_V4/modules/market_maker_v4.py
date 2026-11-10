class MarketMakerV4:
    def __init__(self, exchange):
        self.ex = exchange

    async def provide_liquidity(self, symbol, depth=5):
        """Places Limit Orders at the Best Bid/Ask to capture rebates"""
        order_book = await self.ex.fetch_order_book(symbol)
        best_bid = order_book['bids'][0][0]
        best_ask = order_book['asks'][0][0]
        
        # Place orders 0.01% inside the spread to capture the trade
        bid_price = best_bid * 0.9999
        ask_price = best_ask * 1.0001
        
        print(f"MM Strategy: Placing Limit Buy at {bid_price} and Sell at {ask_price}")
        # await self.ex.create_limit_buy_order(symbol, 0.01, bid_price)
        # await self.ex.create_limit_sell_order(symbol, 0.01, ask_price)
