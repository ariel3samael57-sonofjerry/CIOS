import math
from statistics import pstdev


def hurst_rs(series):
    n = len(series)
    if n < 4:
        raise ValueError
    mean = sum(series) / n
    Y = []
    cum = 0.0
    for x in series:
        cum += x - mean
        Y.append(cum)
    R = max(Y) - min(Y)
    S = pstdev(series)
    if S == 0:
        return 0.0
    return math.log(R / S) / math.log(n)


if __name__ == "__main__":
    assert hurst_rs([5] * 10) == 0.0
    h = hurst_rs(list(range(1, 17)))
    assert abs(h - 0.6988) < 0.01
    print("PASS")
