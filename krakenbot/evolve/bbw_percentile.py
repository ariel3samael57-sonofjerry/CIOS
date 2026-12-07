import math

def bbw(closes, period):
    if period < 2:
        raise ValueError("Period must be greater than 1")
    
    mean = sum(closes[:period]) / period
    variance = sum((x - mean) ** 2 for x in closes[:period]) / period
    stdev = math.sqrt(variance)
    upper_band = mean + stdev
    lower_band = mean - stdev
    return (upper_band - lower_band) / mean

def bbw_percentile(closes, period, lookback):
    bbw_values = [bbw(closes[i:i+period], period) for i in range(len(closes) - period + 1)]
    latest_bbw = bbw(closes[-period:], period)
    sorted_bbw = sorted(bbw_values)
    rank = bisect.bisect_left(sorted_bbw, latest_bbw)
    return rank / len(sorted_bbw)

if __name__ == "__main__":
    import bisect
    assert abs(bbw([1,2,3], 3) - 1.632993161855452) < 1e-9, "Test 1 failed"
    assert bbw([10] * 25, 20) == 0.0, "Test 2 failed"
    assert bbw_percentile([10] * 25, 20, 5) == 1.0, "Test 3 failed"
    print("PASS")
