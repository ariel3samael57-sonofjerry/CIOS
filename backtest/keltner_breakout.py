def keltner_backtest(prices, ema, atr, mult=2.0):
    upper = [e + mult*a for e,a in zip(ema,atr)]
    lower = [e - mult*a for e,a in zip(ema,atr)]
    pos = 0
    pnl = 0.0
    for i in range(1,len(prices)):
        if prices[i] > upper[i-1] and pos <= 0: pos = 1
        elif prices[i] < lower[i-1] and pos >= 0: pos = -1
        pnl += pos * (prices[i]-prices[i-1])
    return pnl
