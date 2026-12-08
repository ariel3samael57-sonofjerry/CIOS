def cci(highs, lows, closes, period):
    if len(highs) != len(lows) or len(lows) != len(closes):
        raise ValueError
    if period < 1:
        raise ValueError
    n = len(closes)
    result = [None] * n
    for i in range(period - 1, n):
        tp = [(highs[j] + lows[j] + closes[j]) / 3 for j in range(i - period + 1, i + 1)]
        sma = sum(tp) / period
        md = sum(abs(x - sma) for x in tp) / period
        if md == 0:
            result[i] = 0.0
        else:
            result[i] = (tp[-1] - sma) / (0.015 * md)
    return result

def cci_filter(highs, lows, closes, period, threshold=100.0):
    vals = cci(highs, lows, closes, period)
    return [False if x is None or x < threshold else True for x in vals]

if __name__ == "__main__":
    assert cci([1,2,3],[1,2,3],[1,2,3],3) == [None,None,100.0]
    assert cci([3,2,1],[3,2,1],[3,2,1],3)[-1] == -100.0
    assert cci([10]*30,[10]*30,[10]*30,20)[-1] == 0.0
    assert cci_filter([1,2,3],[1,2,3],[1,2,3],3) == [False,False,True]
    assert cci_filter([10]*30,[10]*30,[10]*30,20)[-1] is False
    try:
        cci([1],[1],[1,2],1)
        assert False
    except ValueError:
        pass
    try:
        cci([1],[1],[1],0)
        assert False
    except ValueError:
        pass
    print("PASS")
