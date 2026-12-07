import math

def rsi(closes, period):
    if period < 1:
        raise ValueError("Period must be greater than 0")
    
    results = [None] * (len(closes) - period)
    avg_gain = avg_loss = 0.0

    for i in range(period, len(closes)):
        delta = closes[i] - closes[i - 1]
        if delta > 0:
            avg_gain += delta
        elif delta < 0:
            avg_loss -= delta

        if i >= 2 * period:
            avg_gain = (avg_gain * (period - 1) + closes[i] - closes[i - period]) / period
            avg_loss = (avg_loss * (period - 1) - closes[i] + closes[i - period]) / period

        if avg_loss == 0 and avg_gain > 0:
            results.append(100.0)
        elif avg_loss == 0 and avg_gain == 0:
            results.append(50.0)
        elif avg_gain == 0 and avg_loss > 0:
            results.append(0.0)
        else:
            rs = avg_gain / avg_loss
            results.append((rs - 1) * 100)
    
    return results + [None] * (period - 1)

def reversion_signals(closes, period, lo=30.0, hi=70.0):
    signals = []
    for i in range(len(closes) - 1):
        if closes[i] < lo <= closes[i + 1]:
            signals.append(1)
        elif closes[i] > hi >= closes[i + 1]:
            signals.append(-1)
        else:
            signals.append(0)
    return signals + [0] * (period - 1)

if __name__ == "__main__":
    assert rsi([10, 11, 10, 11, 10, 11], 2) == [None, None, 50.0, 75.0, 37.5, 68.75], "Test 1 failed"
    assert rsi(list(range(1, 21)), 14)[14] == 100.0, "Test 2 failed"
    assert rsi(list(range(20, 0, -1)), 14)[14] == 0.0, "Test 3 failed"
    assert rsi([5] * 20, 14)[14] == 50.0, "Test 4 failed"
    assert reversion_signals([10, 11, 10, 11, 10, 11], 2, lo=40.0, hi=60.0) == [0, 0, 0, 0, -1, 1], "Test 5 failed"
    print("PASS")
