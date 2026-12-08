import statistics
import bisect


def bbw(closes, period=20):
    if period < 2:
        raise ValueError
    result = [None] * (period - 1)
    for i in range(period - 1, len(closes)):
        window = closes[i - period + 1:i + 1]
        mid = statistics.mean(window)
        pstdev = statistics.pstdev(window)
        upper = mid + 2 * pstdev
        lower = mid - 2 * pstdev
        width = (upper - lower) / mid if mid != 0 else 0.0
        result.append(width)
    return result


def bbw_percentile(closes, period, lookback):
    if period < 2:
        raise ValueError
    widths = bbw(closes, period)
    defined = [w for w in widths if w is not None]
    if not defined:
        return 0.0
    last_n = defined[-lookback:] if len(defined) >= lookback else defined
    latest = last_n[-1]
    count = sum(1 for v in last_n if v <= latest)
    return count / len(last_n)


if __name__ == "__main__":
    assert abs(bbw([1, 2, 3], 3)[-1] - 1.632993161855452) < 1e-9
    assert bbw([10] * 25, 20)[-1] == 0.0
    assert bbw_percentile([10] * 25, 20, 5) == 1.0
    print("PASS")
