import math

def hurst_rs(data):
    if len(data) < 4:
        raise ValueError("Data length must be at least 4")

    n = len(data)
    mean = sum(data) / n
    cum_devs = [sum(data[:i]) - i * mean for i in range(1, n)]
    cum_dev_range = max(cum_devs) - min(cum_devs)

    if cum_dev_range == 0:
        return 0.0

    pop_std_dev = math.sqrt(sum((x - mean) ** 2 for x in data) / n)
    return math.log(cum_dev_range / pop_std_dev) / math.log(n)

if __name__ == "__main__":
    assert hurst_rs([5] * 10) == 0.0
    assert abs(hurst_rs(list(range(1, 17))) - 0.6988) < 0.02
    print("PASS")
