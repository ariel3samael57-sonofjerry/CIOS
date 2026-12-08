import sys


def cmo(closes, period):
    if period < 1:
        raise ValueError
    if len(closes) < period:
        return [None] * len(closes)
    result = [None] * period
    for i in range(period, len(closes) + 1):
        window = closes[i - period:i]
        deltas = [window[j] - window[j - 1] for j in range(1, period)]
        gains = sum(d for d in deltas if d > 0)
        losses = sum(abs(d) for d in deltas if d < 0)
        if gains + losses == 0:
            result.append(0.0)
        else:
            result.append(100.0 * (gains - losses) / (gains + losses))
    return result


if __name__ == "__main__":
    assert cmo([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5)[-1] == 100.0
    assert cmo([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 5)[-1] == -100.0
    assert cmo([7] * 10, 5)[-1] == 0.0
    assert abs(cmo([1, 3, 2], 2)[-1] - 100 * (2 - 1) / (2 + 1)) < 1e-9
    try:
        cmo([1, 2, 3], 0)
        assert False
    except ValueError:
        pass
    print("PASS")
    sys.exit(0)
