import numpy as np

def vwap(prices, volumes):
    """
    Calculate Volume Weighted Average Price (VWAP).
    
    :param prices: List of prices
    :param volumes: List of volumes
    :return: VWAP value
    """
    if len(prices) != len(volumes) or sum(volumes) == 0:
        raise ValueError("Length mismatch or zero total volume")
    return np.sum(np.array(prices) * np.array(volumes)) / sum(volumes)

def vwap_deviation(prices, volumes):
    """
    Calculate the deviation of the latest price from the VWAP.
    
    :param prices: List of prices
    :param volumes: List of volumes
    :return: Deviation value
    """
    if len(prices) < 2 or sum(volumes) == 0:
        raise ValueError("Not enough data points or zero total volume")
    last_price = prices[-1]
    current_vwap = vwap(prices, volumes)
    return (last_price - current_vwap) / current_vwap

if __name__ == "__main__":
    try:
        prices = [10, 20]
        volumes = [1, 3]
        print(f"VWAP: {vwap(prices, volumes)}")
        print(f"Deviation: {vwap_deviation(prices, volumes)}")
    except Exception as e:
        print(f"Error: {e}")
    assert abs(vwap([10, 20], [1, 3]) - 17.5) < 1e-12, "VWAP calculation error"
    assert abs(vwap_deviation([10, 20], [1, 3]) - 0.14285714285714285) < 1e-12, "VWAP deviation calculation error"
    print("PASS")
