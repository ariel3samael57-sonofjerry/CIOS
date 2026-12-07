import numpy as np

def vol_target_size(returns, target_vol, periods_per_year=252):
    """
    Calculate the target position size based on historical returns and target volatility.

    :param returns: List of historical returns.
    :param target_vol: Target volatility level.
    :param periods_per_year: Number of periods per year (default is 252 for daily data).
    :return: Target position size.
    """
    realized_vol = np.std(returns) * np.sqrt(periods_per_year)
    size = min(1.0, target_vol / realized_vol if realized_vol != 0 else 1.0)
    return size

if __name__ == "__main__":
    # Test cases
    returns_test1 = [0.01, -0.01] * 50
    target_vol_test1 = 0.10
    print(f"Test 1: {vol_target_size(returns_test1, target_vol_test1)}")  # Should be close to 0.630

    returns_test2 = [0] * 10
    target_vol_test2 = 0.10
    print(f"Test 2: {vol_target_size(returns_test2, target_vol_test2)}")  # Should be 1.0
