def maxdd_sim(returns):
    """
    Calculate the maximum drawdown of a series of returns.

    :param returns: List of daily returns as floats.
    :return: Tuple containing the maximum drawdown and the index of the trough.
    """
    if not returns:
        return 0.0, 0

    max_drawdown = 0.0
    current_max = 1.0
    trough_index = 0
    current_index = 0

    for i, ret in enumerate(returns):
        current_max = max(current_max * (1 + ret), 1.0)
        drawdown = (current_max - (1 + ret)) / current_max
        if drawdown > max_drawdown:
            max_drawdown = drawdown
            trough_index = current_index
        current_index += 1

    return max_drawdown, trough_index

if __name__ == "__main__":
    test_returns = [0.10, -0.10, 0.10, -0.05]
    max_dd, trough_idx = maxdd_sim(test_returns)
    print(f"Max Drawdown: {max_dd}, Trough Index: {trough_idx}")
    assert abs(max_dd - 0.10) < 1e-9, "Test failed"
    assert trough_idx == 2, "Test failed"
    print("PASS")
