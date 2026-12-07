import math

def ema(values, period):
    if period < 1:
        raise ValueError("period must be greater than 0")
    if period >= len(values):
        raise ValueError("period must be less than the length of values")
    k = 2 / (period + 1)
    result = [None] * (len(values) - period + 1)
    result[period - 1] = sum(values[:period]) / period
    for i in range(period, len(values)):
        result[i - period + 1] = values[i] * k + result[i - period] * (1 - k)
    return result

def macd(closes, fast=12, slow=26, signal=9):
    ema_fast = ema(closes, fast)
    ema_slow = ema(closes, slow)
    macd_line = [None] * (max(len(ema_fast), len(ema_slow)) - signal + 1)
    signal_line = [None] * (max(len(ema_fast), len(ema_slow)) - signal + 1)
    hist = [None] * (max(len(ema_fast), len(ema_slow)) - signal + 1)
    for i in range(signal, len(macd_line)):
        macd_line[i] = ema_fast[i] - ema_slow[i]
        signal_line[i] = ema(macd_line[i:], signal)[-1]
        hist[i] = macd_line[i] - signal_line[i]
    return macd_line, signal_line, hist

def crossovers(closes, fast=12, slow=26, signal=9):
    if fast < slow:
        raise ValueError("fast must be greater than or equal to slow")
    macd_line, _, _ = macd(closes, fast, slow, signal)
    signal_line, _, _ = macd(closes, signal, signal, signal)
    result = [0] * len(closes)
    for i in range(1, len(result)):
        if macd_line[i] > signal_line[i] and macd_line[i - 1] <= signal_line[i - 1]:
            result[i] = 1
        elif macd_line[i] < signal_line[i] and macd_line[i - 1] >= signal_line[i - 1]:
            result[i] = -1
    return result

if __name__ == "__main__":
    assert ema([1, 2, 3, 4], 2) == [None, 1.5, 2.5, 3.5]
    assert macd([1, 2, 3, 4, 5, 6], 2, 3, 2)[0][-1] == 0.5
    assert macd([1, 2, 3, 4, 5, 6], 2, 3, 2)[1][-1] == 0.5
    assert macd([1, 2, 3, 4, 5, 6], 2, 3, 2)[2][-1] == 0.0
    assert crossovers([5, 5, 5, 5, 1, 1, 1, 1], 2, 3, 2) == [0, 0, 0, 0, -1, 0, 1, 0]
    print("PASS")
