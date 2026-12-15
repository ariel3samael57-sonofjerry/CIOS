def wma(prices, period):
    if len(prices) < period:
        return None
    weights = list(range(1, period + 1))
    return sum(p * w for p, w in zip(prices[-period:], weights)) / sum(weights)

def hull_moving_average(prices, period):
    if len(prices) < period:
        return None
    half = period // 2
    sqrt_period = int(period ** 0.5)
    wma_half = wma(prices, half)
    wma_full = wma(prices, period)
    if wma_half is None or wma_full is None:
        return None
    raw = 2 * wma_half - wma_full
    return wma([raw], sqrt_period)
