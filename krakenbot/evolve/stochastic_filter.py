import sys


def stochastic_k(highs, lows, closes, period):
    if len(highs) != len(lows) or len(lows) != len(closes):
        raise ValueError("length mismatch")
    n = len(closes)
    if n < period:
        return [None] * n
    k = [None] * (period - 1)
    for i in range(period - 1, n):
        lo_win = min(lows[i - period + 1:i + 1])
        hi_win = max(highs[i - period + 1:i + 1])
        if hi_win == lo_win:
            k.append(50.0)
        else:
            k.append(100.0 * (closes[i] - lo_win) / (hi_win - lo_win))
    return k


def stochastic_signals(highs, lows, closes, period, lo=20, hi=80):
    k = stochastic_k(highs, lows, closes, period)
    sig = [0] * len(k)
    for i in range(1, len(k)):
        if k[i - 1] is None or k[i] is None:
            sig[i] = 0
        elif k[i - 1] < lo <= k[i]:
            sig[i] = 1
        elif k[i - 1] > hi >= k[i]:
            sig[i] = -1
        else:
            sig[i] = 0
    return sig


if __name__ == "__main__":
    highs = [10, 11, 12]
    lows = [9, 9, 9]
    closes = [10, 10, 11]
    k = stochastic_k(highs, lows, closes, 3)
    assert abs(k[-1] - 66.66666666666667) < 1e-9
    kflat = stochastic_k([5] * 5, [5] * 5, [5] * 5, 5)
    assert kflat[-1] == 50.0
    try:
        stochastic_k([1, 2], [1], [1, 2], 2)
    except ValueError:
        pass
    else:
        assert False
    sig = stochastic_signals([10, 11, 12, 13], [9, 9, 9, 9], [10, 10, 11, 9], 3, 20, 80)
    assert sig[-1] == -1
    print("PASS")
    sys.exit(0)
