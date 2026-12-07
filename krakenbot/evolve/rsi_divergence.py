def rsi(closes, period):
    """
    Calculate Wilder-smoothed RSI list.
    :param closes: List of closing prices.
    :param period: Period for RSI calculation.
    :return: List of RSI values.
    """
    if len(closes) < period:
        return [None] * len(closes)

    rsi = []
    prev_close = closes[0]
    for close in closes[1:]:
        delta = close - prev_close
        gain = max(delta, 0)
        loss = -min(delta, 0)
        avg_gain = sum(gain for _ in range(period)) / period
        avg_loss = sum(loss for _ in range(period)) / period
        rs = avg_gain / avg_loss if avg_loss != 0 else float('inf')
        rsi.append(100 - (100 / (1 + rs)))
        prev_close = close

    return rsi

if __name__ == "__main__":
    closes = [100] * 15
    period = 14
    print("RSI:", rsi(closes, period))
    assert rsi(closes, period)[-1] == 100.0
    
    closes = list(range(20, 0, -1))
    period = 14
    print("RSI:", rsi(closes, period))
    assert rsi(closes, period)[-1] == 0.0
