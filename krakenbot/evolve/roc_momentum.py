import math

def roc(values, period):
    if period < 1:
        raise ValueError("Period must be greater than 0")
    result = [None] * len(values)
    for i in range(period, len(values)):
        if values[i - period] == 0:
            raise ValueError("Previous value cannot be zero")
        result[i] = ((values[i] - values[i - period]) / values[i - period]) * 100.0
    return result

def roc_signals(values, period):
    if period < 1:
        raise ValueError("Period must be greater than 0")
    result = [0] * len(values)
    for i in range(1, len(values)):
        if values[i] is None or values[i - 1] is None:
            continue
        if values[i - 1] <= 0 < values[i]:
            result[i] = 1
        elif values[i - 1] >= 0 > values[i]:
            result[i] = -1
    return result

if __name__ == "__main__":
    assert roc([100, 110, 121], 1) == [None, 10.0, 10.0], "Test case 1 failed"
    assert roc([100, 90, 99], 2) == [None, None, -1.0], "Test case 2 failed"
    assert roc_signals([100, 110, 99], 1) == [0, 0, -1], "Test case 3 failed"
    print("PASS")
