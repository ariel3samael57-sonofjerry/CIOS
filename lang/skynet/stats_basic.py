import math


def mean(values):
    return sum(values) / len(values)


def median(values):
    s = sorted(values)
    n = len(s)
    m = n // 2
    if n % 2:
        return float(s[m])
    return (s[m - 1] + s[m]) / 2


def pstdev(values):
    m = mean(values)
    var = sum((x - m) ** 2 for x in values) / len(values)
    return math.sqrt(var)


def quantile(values, q):
    s = sorted(values)
    n = len(s)
    idx = max(0, math.ceil(q * n) - 1)
    return s[idx]
