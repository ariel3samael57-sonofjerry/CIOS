import statistics


def ema(values, period):
    if period < 1:
        raise ValueError
    n = len(values)
    if n < period:
        return [None] * n
    res = [None] * (period - 1)
    seed = statistics.mean(values[:period])
    res.append(seed)
    k = 2 / (period + 1)
    prev = seed
    for v in values[period:]:
        curr = (v - prev) * k + prev
        res.append(curr)
        prev = curr
    return res


def trend_state(closes, fast, slow):
    if fast >= slow:
        raise ValueError
    ef = ema(closes, fast)
    es = ema(closes, slow)
    out = []
    for f, s in zip(ef, es):
        if f is None or s is None:
            out.append(0)
        elif f > s:
            out.append(1)
        elif f < s:
            out.append(-1)
        else:
            out.append(0)
    return out


def dual_ema_signals(closes, fast, slow):
    if fast >= slow:
        raise ValueError
    ef = ema(closes, fast)
    es = ema(closes, slow)
    out = [0] * len(closes)
    for i in range(1, len(closes)):
        if ef[i] is None or es[i] is None or ef[i-1] is None or es[i-1] is None:
            continue
        if ef[i-1] <= es[i-1] and ef[i] > es[i]:
            out[i] = 1
        elif ef[i-1] >= es[i-1] and ef[i] < es[i]:
            out[i] = -1
    return out


if __name__ == "__main__":
    assert trend_state([1,2,3,4,5,6],2,3) == [0,0,1,1,1,1]
    assert dual_ema_signals([1,2,3,4,5,6],2,3) == [0,0,0,0,0,0]
    assert trend_state([5,5,5,5,1,1,1,1],2,3) == [0,0,0,0,-1,-1,-1,-1]
    assert dual_ema_signals([5,5,5,5,1,1,1,1],2,3) == [0,0,0,0,-1,0,0,0]
    print("PASS")
