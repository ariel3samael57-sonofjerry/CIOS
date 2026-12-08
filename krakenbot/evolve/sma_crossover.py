def sma(values, period):
    if period <= 0:
        return [None] * len(values)
    res = [None] * len(values)
    for i in range(period - 1, len(values)):
        res[i] = sum(values[i - period + 1:i + 1]) / period
    return res

def sma_crossovers(closes, fast, slow):
    fs = sma(closes, fast)
    ss = sma(closes, slow)
    res = [0] * len(closes)
    for i in range(1, len(closes)):
        if fs[i] is None or ss[i] is None or fs[i-1] is None or ss[i-1] is None:
            res[i] = 0
        elif fs[i-1] <= ss[i-1] and fs[i] > ss[i]:
            res[i] = 1
        elif fs[i-1] >= ss[i-1] and fs[i] < ss[i]:
            res[i] = -1
        else:
            res[i] = 0
    return res
