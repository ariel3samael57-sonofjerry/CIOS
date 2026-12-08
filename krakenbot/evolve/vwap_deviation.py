def vwap(prices, volumes):
    if len(prices) != len(volumes):
        raise ValueError("length mismatch")
    total_vol = sum(volumes)
    if total_vol == 0:
        raise ValueError("zero total volume")
    return sum(p * v for p, v in zip(prices, volumes)) / total_vol

def vwap_deviation(prices, volumes):
    if len(prices) != len(volumes):
        raise ValueError("length mismatch")
    vw = vwap(prices, volumes)
    last = prices[-1]
    return (last - vw) / vw

if __name__ == "__main__":
    prices = [10, 20]
    vols = [1, 3]
    assert abs(vwap(prices, vols) - 17.5) < 1e-12
    dev = vwap_deviation(prices, vols)
    assert abs(dev - (20 - 17.5) / 17.5) < 1e-12
    assert vwap_deviation([10], [5]) == 0.0
    print("PASS")
