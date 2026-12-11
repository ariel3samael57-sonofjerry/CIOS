def walkforward_momentum(prices, window=20):
    signals = []
    for i in range(window, len(prices)):
        mom = prices[i] - prices[i-window]
        signals.append(1 if mom > 0 else -1)
    return signals

def backtest(prices):
    sig = walkforward_momentum(prices)
    return sum(p*s for p,s in zip(prices[20:], sig))
