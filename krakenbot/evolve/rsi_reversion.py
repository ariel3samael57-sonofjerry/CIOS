def rsi(closes, period):
    if period < 1:
        raise ValueError
    n = len(closes)
    if n == 0:
        return []
    out = [None] * n
    if n <= period:
        return out
    deltas = [closes[i] - closes[i-1] for i in range(1, n)]
    first = deltas[:period]
    avg_gain = sum(d for d in first if d > 0) / period
    avg_loss = sum(-d for d in first if d < 0) / period
    if avg_loss == 0 and avg_gain > 0:
        out[period] = 100.0
    elif avg_gain == 0 and avg_loss > 0:
        out[period] = 0.0
    else:
        rs = avg_gain / avg_loss if avg_loss != 0 else 0
        out[period] = 100 - 100 / (1 + rs) if avg_loss != 0 or avg_gain != 0 else 50.0
    for i in range(period + 1, n):
        delta = deltas[i-1]
        gain = max(delta, 0)
        loss = max(-delta, 0)
        avg_gain = (avg_gain * (period - 1) + gain) / period
        avg_loss = (avg_loss * (period - 1) + loss) / period
        if avg_loss == 0 and avg_gain > 0:
            out[i] = 100.0
        elif avg_gain == 0 and avg_loss > 0:
            out[i] = 0.0
        elif avg_gain == 0 and avg_loss == 0:
            out[i] = 50.0
        else:
            rs = avg_gain / avg_loss
            out[i] = 100 - 100 / (1 + rs)
    return out

def reversion_signals(closes, period, lo=30.0, hi=70.0):
    r = rsi(closes, period)
    n = len(r)
    sig = [0] * n
    for i in range(1, n):
        if r[i-1] is None or r[i] is None:
            continue
        if r[i-1] < lo <= r[i]:
            sig[i] = 1
        elif r[i-1] > hi >= r[i]:
            sig[i] = -1
    return sig

if __name__ == "__main__":
    assert rsi([10,11,10,11,10,11],2) == [None,None,50.0,75.0,37.5,68.75]
    assert rsi(list(range(1,21)),14)[14] == 100.0
    assert rsi(list(range(20,0,-1)),14)[14] == 0.0
    assert rsi([5]*20,14)[14] == 50.0
    assert reversion_signals([10,11,10,11,10,11],2,lo=40.0,hi=60.0) == [0,0,0,0,-1,1]
    print("PASS")
