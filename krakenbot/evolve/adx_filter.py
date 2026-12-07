import math

def adx(highs, lows, closes, period):
    tr = [max(h - l, abs(h - c), abs(l - c)) for h, l, c in zip(highs[1:], lows[1:], closes)]
    atr = [sum(tr[:i]) / i for i in range(1, len(tr) + 1)]
    plus_dm = [h - p if h > p else 0 for h, p in zip(highs[1:], highs[:-1])]
    minus_dm = [l - m if l < m else 0 for l, m in zip(lows[1:], lows[:-1])]
    di_plus = [p / atr[i] for i, p in enumerate(plus_dm, start=1)]
    di_minus = [m / atr[i] for i, m in enumerate(minus_dm, start=1)]
    dx = [abs(p - m) / (p + m) * 100 for p, m in zip(di_plus, di_minus)]
    adx = [sum(dx[:i]) / i for i in range(1, len(dx) + 1)]
    return adx

def adx_filter(highs, lows, closes, period, threshold=25.0):
    adx_values = adx(highs, lows, closes, period)
    return [value >= threshold if value is not None else False for value in adx_values]

if __name__ == "__main__":
    # Test vectors
    highs = lows = closes = [10] * 30
    period = 14
    assert adx_filter(highs, lows, closes, period)[-1] == 0.0, "Test vector 1 failed"

    highs = [100 + i for i in range(40)]
    lows = [c - 0.5 for c in highs]
    closes = [c + 0.5 for c in highs]
    period = 14
    assert adx_filter(highs, lows, closes, period)[-1] > 50, "Test vector 2 failed"

    try:
        adx_filter([10] * 30, [10] * 30, [10] * 29, 14)
    except ValueError as e:
        assert str(e) == "length mismatch", "Test vector 3 failed"

    print("PASS")
