import sys

def _sma(vals, n):
    if len(vals) < n: return None
    return sum(vals[-n:]) / n

def rsi_value(closes, period):
    n = len(closes)
    if n <= period: return [None] * n
    gains = [max(closes[i] - closes[i-1], 0) for i in range(1, n)]
    losses = [max(closes[i-1] - closes[i], 0) for i in range(1, n)]
    rsi = [None] * n
    for i in range(period, n):
        g = _sma(gains[:i], period)
        l = _sma(losses[:i], period)
        if l == 0: rs = 100.0
        else: rs = g / l
        rsi[i] = 100 - 100 / (1 + rs)
    return rsi

def rsi_filter(closes, period, lo=30, hi=70):
    rsi = rsi_value(closes, period)
    sig = [0] * len(closes)
    for i in range(1, len(closes)):
        if rsi[i-1] is None or rsi[i] is None: continue
        if rsi[i-1] < lo <= rsi[i]: sig[i] = 1
        elif rsi[i-1] > hi >= rsi[i]: sig[i] = -1
    return rsi, sig

if __name__ == "__main__":
    closes = [100,99,98,97,96,95,96,97,98,99,100,101,102,103,104,105]
    period = 5
    rsi, signals = rsi_filter(closes, period)
    assert len(signals) == 16
    assert all(s in {-1,0,1} for s in signals)
    assert signals[0] == 0
    assert rsi_value(closes,5)[-1] > 50
    print("PASS")
    sys.exit(0)
