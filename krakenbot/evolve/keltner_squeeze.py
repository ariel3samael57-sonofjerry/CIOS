import math
import statistics

def sma(values, period):
    result = [None] * len(values)
    for i in range(period - 1, len(values)):
        window = values[i - period + 1:i + 1]
        result[i] = sum(window) / period
    return result

def atr_simple(highs, lows, closes, period):
    result = [None] * len(closes)
    tr = [0.0] * len(closes)
    for i in range(1, len(closes)):
        tr[i] = max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1]))
    for i in range(period, len(closes)):
        window = tr[i - period + 1:i + 1]
        result[i] = sum(window) / period
    return result

def squeeze_on(closes, highs, lows, period=20):
    if len(closes) != len(highs) or len(closes) != len(lows):
        raise ValueError("length mismatch")
    n = len(closes)
    result = [False] * n
    bb = [None] * n
    kc = atr_simple(highs, lows, closes, period)
    for i in range(period - 1, n):
        window = closes[i - period + 1:i + 1]
        if len(window) < 2:
            continue
        bb[i] = 2 * statistics.pstdev(window)
    for i in range(period, n):
        if bb[i] is None or kc[i] is None:
            result[i] = False
        else:
            result[i] = bb[i] <= 1.5 * kc[i]
    return result

if __name__ == "__main__":
    closes = [10] * 30
    highs = closes[:]
    lows = closes[:]
    s = squeeze_on(closes, highs, lows, 20)
    assert len(s) == 30
    assert s[-1] is True
    closes2 = [10] * 19 + [30]
    highs2 = [c + 0.1 for c in closes2]
    lows2 = [c - 0.1 for c in closes2]
    s2 = squeeze_on(closes2, highs2, lows2, 20)
    assert len(s2) == 30
    assert s2[-1] is False
    try:
        squeeze_on([1,2], [1], [1])
        assert False
    except ValueError:
        pass
    print("PASS")
