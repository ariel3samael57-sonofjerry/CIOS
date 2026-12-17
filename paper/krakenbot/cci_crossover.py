def cci_crossover(prices, period=20):
    if len(prices) < period:
        return None
    tp = [(h+l+c)/3 for h,l,c in prices]
    sma = sum(tp[-period:]) / period
    mad = sum(abs(x - sma) for x in tp[-period:]) / period
    cci = (tp[-1] - sma) / (0.015 * mad) if mad else 0
    prev_cci = (tp[-2] - sma) / (0.015 * mad) if mad else 0
    if prev_cci < -100 <= cci:
        return "buy"
    if prev_cci > 100 >= cci:
        return "sell"
    return None
