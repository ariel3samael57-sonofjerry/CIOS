import math

def true_range(highs, lows, closes):
    tr = [highs[0] - lows[0]]
    for i in range(1, len(highs)):
        tr.append(max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1])))
    return tr

def atr(highs, lows, closes, period):
    if period < 1:
        raise ValueError("Period must be greater than 0")
    tr = true_range(highs, lows, closes)
    atr_values = [None] * (period - 1)
    for i in range(period - 1, len(tr)):
        atr_values.append(sum(tr[i-period+1:i+1]) / period)
    return atr_values

def atr_bands(highs, lows, closes, period, mult=2.0):
    atr_values = atr(highs, lows, closes, period)
    upper = [None] * (len(atr_values) - 1)
    lower = [None] * (len(atr_values) - 1)
    for i in range(len(atr_values) - 1):
        upper[i] = closes[i] + mult * atr_values[i]
        lower[i] = closes[i] - mult * atr_values[i]
    return upper, lower

if __name__ == "__main__":
    highs = [2, 3, 4]
    lows = [1, 2, 3]
    closes = [1.5, 2.5, 3.5]
    period = 2
    expected_upper = [None, 6.5]
    expected_lower = [None, 0.5]
    upper, lower = atr_bands(highs, lows, closes, period)
    assert math.isclose(upper[1], expected_upper[1], rel_tol=1e-9), f"Expected {expected_upper}, got {upper}"
    assert math.isclose(lower[1], expected_lower[1], rel_tol=1e-9), f"Expected {expected_lower}, got {lower}"
    print("PASS")
