def true_range(highs, lows, closes):
    return [max(h - l, abs(h - c), abs(l - c)) for h, l, c in zip(highs, lows, closes)]

def atr(highs, lows, closes, period):
    tr = true_range(highs, lows, closes)
    sma = sum(tr[:period]) / period
    for i in range(period, len(tr)):
        sma += (tr[i] - sma) / period
    return [None] * (period - 1) + [sma]

def breakout_signals(closes, atrs, mult):
    signals = []
    for i in range(1, len(closes)):
        if atrs[i-1] is not None and closes[i] > closes[i-1] + mult * atrs[i-1]:
            signals.append(1)
        else:
            signals.append(0)
    return signals

if __name__ == "__main__":
    closes = [100, 100, 100, 100, 100, 110]
    highs = lows = closes
    period = 3
    atr_values = atr(highs, lows, closes, period)
    assert abs(atr_values[-1] - (0 + 0 + 10) / 3) < 1e-9, "ATR calculation failed"
    
    signals = breakout_signals(closes, atr_values, 1.0)
    assert signals == [0, 0, 0, 0, 0, 1], "Breakout signal calculation failed"
    print("PASS")
