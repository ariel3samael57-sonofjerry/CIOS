"""
On-Balance Volume Indicator implementation.
"""

def obv(closes, volumes):
    """
    Calculate On-Balance Volume (OBV).
    """
    if len(closes) != len(volumes):
        raise ValueError("Length mismatch between closes and volumes.")
    if not closes or not volumes:
        raise ValueError("Empty input.")

    obv_list = [None] * len(closes)
    obv_list[0] = volumes[0]
    for i in range(1, len(closes)):
        if closes[i] > closes[i - 1]:
            obv_list[i] = obv_list[i - 1] + volumes[i]
        elif closes[i] < closes[i - 1]:
            obv_list[i] = obv_list[i - 1] - volumes[i]
        else:
            obv_list[i] = obv_list[i - 1]

    return obv_list

def obv_trend(closes, volumes):
    """
    Determine the trend of OBV.
    """
    obv_values = obv(closes, volumes)
    if obv_values[-1] > obv_values[0]:
        return 1
    elif obv_values[-1] < obv_values[0]:
        return -1
    else:
        return 0

if __name__ == "__main__":
    # Self-test cases
    assert obv([10, 11, 10, 10, 12], [5, 3, 2, 4, 1]) == [5, 8, 6, 6, 7], "Test case 1 failed"
    assert obv_trend([10, 11, 10, 10, 12], [5, 3, 2, 4, 1]) == 1, "Test case 2 failed"
    assert obv([5], [7]) == [7], "Test case 3 failed"
    print("PASS")
