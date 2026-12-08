import sys

def ema(values, period):
    if period < 1:
        raise ValueError
    n = len(values)
    if n < period:
        return [None] * n
    result = [None] * n
    s = 0.0
    for i in range(period):
        s += values[i]
    result[period-1] = s / period
    k = 2.0 / (period + 1)
    for i in range(period, n):
        result[i] = values[i] * k + result[i-1] * (1 - k)
    return result

def macd(closes, fast=12, slow=26, signal=9):
    if fast >= slow:
        raise ValueError
    if fast < 1 or slow < 1 or signal < 1:
        raise ValueError
    ema_fast = ema(closes, fast)
    ema_slow = ema(closes, slow)
    n = len(closes)
    macd_line = [None] * n
    for i in range(slow-1, n):
        if ema_fast[i] is not None and ema_slow[i] is not None:
            macd_line[i] = ema_fast[i] - ema_slow[i]
    sig_vals = [x for x in macd_line if x is not None]
    sig_ema = ema(sig_vals, signal)
    signal_line = [None] * n
    start_sig = slow + signal - 2
    j = 0
    for i in range(n):
        if macd_line[i] is not None and j < len(sig_ema) and sig_ema[j] is not None:
            signal_line[i] = sig_ema[j]
            j += 1
    hist = [None] * n
    for i in range(n):
        if macd_line[i] is not None and signal_line[i] is not None:
            hist[i] = macd_line[i] - signal_line[i]
    return macd_line, signal_line, hist

def crossovers(closes, fast=12, slow=26, signal=9):
    m, s, _ = macd(closes, fast, slow, signal)
    n = len(closes)
    res = [0] * n
    for i in range(1, n):
        if m[i] is not None and s[i] is not None and m[i-1] is not None and s[i-1] is not None:
            if m[i-1] <= s[i-1] and m[i] > s[i]:
                res[i] = 1
            elif m[i-1] >= s[i-1] and m[i] < s[i]:
                res[i] = -1
    return res

if __name__ == "__main__":
    assert ema([1,2,3,4],2) == [None,1.5,2.5,3.5]
    ml,sl,hl = macd([1,2,3,4,5,6],2,3,2)
    assert ml[-1] == 0.5 and sl[-1] == 0.5 and hl[-1] == 0.0
    assert crossovers([5,5,5,5,1,1,1,1],2,3,2) == [0,0,0,0,-1,0,1,0]
    try:
        macd([1,2],3,2,1)
    except ValueError:
        pass
    else:
        assert False
    print("PASS")
