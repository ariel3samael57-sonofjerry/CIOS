import math
import statistics

def hurst_rs(series):
    n = len(series)
    if n < 4:
        raise ValueError
    m = sum(series) / n
    devs = [x - m for x in series] + [0]
    Y = []
    cum = 0.0
    for d in devs:
        cum += d
        Y.append(cum)
    R = max(Y) - min(Y)
    S = statistics.pstdev(series)
    if S == 0:
        return 0.0
    return math.log(R / S) / math.log(n)

if __name__ == "__main__":
    assert hurst_rs([5]*10) == 0.0
    h = hurst_rs(list(range(1,17)))
    assert 0.6888 <= h <= 0.7088
    print("PASS")
