def true_range(highs, lows, closes):
    n = len(highs)
    tr = [0.0] * n
    if n == 0:
        return tr
    tr[0] = highs[0] - lows[0]
    for i in range(1, n):
        tr[i] = max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1]))
    return tr

def atr(highs, lows, closes, period):
    n = len(highs)
    atr_vals = [None] * n
    if n < period:
        return atr_vals
    tr = true_range(highs, lows, closes)
    for i in range(period-1, n):
        atr_vals[i] = sum(tr[i-period+1:i+1]) / period
    return atr_vals

def atr_bands(highs, lows, closes, period, mult=2.0):
    n = len(highs)
    atr_vals = atr(highs, lows, closes, period)
    upper = [None] * n
    lower = [None] * n
    for i in range(n):
        if atr_vals[i] is not None:
            upper[i] = closes[i] + mult * atr_vals[i]
            lower[i] = closes[i] - mult * atr_vals[i]
    return upper, lower
