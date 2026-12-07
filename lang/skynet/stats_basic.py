import math

def mean(values):
    if not values:
        raise ValueError("Empty values")
    return sum(values) / len(values)

def median(values):
    n = len(values)
    if not n:
        raise ValueError("Empty values")
    sorted_values = sorted(values)
    mid = n // 2
    if n % 2 == 0:
        return (sorted_values[mid - 1] + sorted_values[mid]) / 2
    else:
        return sorted_values[mid]

def pstdev(values):
    if not values:
        raise ValueError("Empty values")
    n = len(values)
    avg = mean(values)
    variance = sum((x - avg) ** 2 for x in values) / n
    return math.sqrt(variance)

def quantile(values, q):
    if not (0 < q <= 1):
        raise ValueError("q must be in (0, 1]")
    n = len(values)
    if not n:
        raise ValueError("Empty values")
    sorted_values = sorted(values)
    index = max(0, int(math.ceil(q * n)) - 1)
    return sorted_values[index]

if __name__ == "__main__":
    assert abs(mean([1, 2, 3, 4]) - 2.5) < 1e-9
    assert abs(median([3, 1, 2]) - 2.0) < 1e-9
    assert abs(median([1, 2, 3, 4]) - 2.5) < 1e-9
    assert abs(pstdev([1, 2, 3]) - 0.816496580927726) < 1e-9
    assert quantile([10, 20, 30, 40], 0.5) == 20
    assert quantile([10, 20, 30, 40], 0.25) == 10
    assert quantile([10, 20, 30, 40], 1.0) == 40
    print("PASS")
