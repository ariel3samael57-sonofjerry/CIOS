import math

def sma(values, period):
    if period < 1:
        raise ValueError("Period must be greater than 0")
    result = [None] * (period - 1)
    for i in range(period - 1, len(values)):
        window = values[i - period + 1:i + 1]
        result.append(sum(window) / len(window))
    return result

def sma_crossovers(closes, fast, slow):
    if fast <= slow:
        raise ValueError("Fast period must be greater than slow period")
    sma_fast = sma(closes, fast)
    sma_slow = sma(closes, slow)
    result = []
    for i in range(len(sma_fast)):
        if i == 0:
            result.append(0)
        elif sma_fast[i - 1] <= sma_slow[i - 1] and sma_fast[i] > sma_slow[i]:
            result.append(1)
        elif sma_fast[i - 1] >= sma_slow[i - 1] and sma_fast[i] < sma_slow[i]:
            result.append(-1)
        else:
            result.append(0)
    return result

if __name__ == "__main__":
    assert sma([1, 2, 3, 4, 5], 3) == [None, None, 2.0, 3.0, 4.0], "Test case 1 failed"
    assert sma_crossovers([5, 5, 5, 5, 1, 1, 1, 1], 2, 3) == [0, 0, 0, 0, -1, 0, 0, 0], "Test case 2 failed"
    assert sma_crossovers([1, 2, 3, 4, 5, 6], 2, 3) == [0, 0, 0, 0, 0, 0], "Test case 3 failed"
    print("PASS")
