"""Basic statistics for Skynet numerics, queue job #3576.

mean, median, pstdev (population) and nearest-rank quantile. Empty input
and q outside (0, 1] raise ValueError. Pure stdlib.
"""
import math


def _require(values):
    s = list(values)
    if not s:
        raise ValueError("empty values")
    return s


def mean(values):
    s = _require(values)
    return sum(s) / len(s)


def median(values):
    s = sorted(_require(values))
    n = len(s)
    m = n // 2
    if n % 2:
        return float(s[m])
    return (s[m - 1] + s[m]) / 2


def pstdev(values):
    s = _require(values)
    m = mean(s)
    return math.sqrt(sum((x - m) ** 2 for x in s) / len(s))


def quantile(values, q):
    """Nearest rank: sort ascending, index = max(0, ceil(q * n) - 1)."""
    if not 0 < q <= 1:
        raise ValueError("q must be in (0, 1]")
    s = sorted(_require(values))
    return s[max(0, math.ceil(q * len(s)) - 1)]


def _check(cond, what="self-test"):
    if not cond:
        raise AssertionError(what)


def _raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


if __name__ == "__main__":
    _check(mean([1, 2, 3, 4]) == 2.5)
    _check(median([3, 1, 2]) == 2.0)
    _check(median([1, 2, 3, 4]) == 2.5)
    _check(abs(pstdev([1, 2, 3]) - 0.816496580927726) <= 1e-9)
    _check(quantile([10, 20, 30, 40], 0.5) == 20)
    _check(quantile([10, 20, 30, 40], 0.25) == 10)
    _check(quantile([10, 20, 30, 40], 1.0) == 40)
    _check(all(_raises(f, []) for f in (mean, median, pstdev)))
    _check(_raises(quantile, [], 0.5))
    _check(_raises(quantile, [1, 2], 0) and _raises(quantile, [1, 2], 1.5))
    print("PASS")
