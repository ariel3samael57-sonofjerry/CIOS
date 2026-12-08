def ema(values, period):
    if period < 1:
        raise ValueError
    n = len(values)
    res = [None] * n
    if n < period:
        return res
    s = sum(values[:period]) / period
    res[period - 1] = s
    k = 2 / (period + 1)
    for i in range(period, n):
        res[i] = values[i] * k + res[i - 1] * (1 - k)
    return res

def macd(closes, fast=12, slow=26, signal=9):
    if fast >= slow:
        raise ValueError
    if fast < 1 or slow < 1 or signal < 1:
        raise ValueError
    ema_fast = ema(closes, fast)
    ema_slow = ema(closes, slow)
    n = len(closes)
    macd_line = [None] * n
    for i in range(slow - 1, n):
        if ema_fast[i] is not None and ema_slow[i] is not None:
            macd_line[i] = ema_fast[i] - ema_slow[i]
    sig_start = slow + signal - 2
    signal_line = [None] * n
    if sig_start < n:
        defined_macd = [x for x in macd_line[slow - 1:] if x is not None]
        if len(defined_macd) >= signal:
            ema_sig = ema(defined_macd, signal)
            for j in range(len(ema_sig)):
                idx = slow - 1 + j
                if idx < n:
                    signal_line[idx] = ema_sig[j]
    hist = [None] * n
    for i in range(n):
        if macd_line[i] is not None and signal_line[i] is not None:
            hist[i] = macd_line[i] - signal_line[i]
    return macd_line, signal_line, hist

def crossovers(closes, fast=12, slow=26, signal=9):
    if fast >= slow:
        raise ValueError
    m, s, _ = macd(closes, fast, slow, signal)
    n = len(closes)
    res = [0] * n
    for i in range(1, n):
        if m[i] is None or s[i] is None or m[i-1] is None or s[i-1] is None:
            res[i] = 0
            continue
        if m[i-1] <= s[i-1] and m[i] > s[i]:
            res[i] = 1
        elif m[i-1] >= s[i-1] and m[i] < s[i]:
            res[i] = -1
        else:
            res[i] = 0
    return res

if __name__ == "__main__":
    assert ema([1,2,3,4],2) == [None,1.5,2.5,3.5]
    ml,sl,h = macd([1,2,3,4,5,6],2,3,2)
    assert ml[-1] == 0.5
    assert sl[-1] == 0.5
    assert h[-1] == 0.0
    assert crossovers([5,5,5,5,1,1,1,1],2,3,2) == [0,0,0,0,-1,0,1,0]
    print("PASS")
