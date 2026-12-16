def backtest(prices, atr, regime):
    pos = 0
    for i in range(1, len(prices)):
        if regime[i] == 0:
            pos = 0
            continue
        if prices[i] > prices[i-1] + atr[i] and pos == 0:
            pos = 1
        elif prices[i] < prices[i-1] - atr[i] and pos == 1:
            pos = 0
    return pos
