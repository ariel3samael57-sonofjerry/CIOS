#!/usr/bin/env python3

def calmar_ratio(returns, drawdowns):
    """
    Calculate the Calmar Ratio.
    
    :param returns: List of returns over time.
    :param drawdowns: List of drawdowns over time.
    :return: Calmar Ratio.
    """
    if len(returns) != len(drawdowns):
        raise ValueError("Returns and Drawdowns lists must have the same length.")

    total_return = sum(returns)
    max_drawdown = max(drawdowns)

    if max_drawdown <= 0:
        return float('inf')

    return total_return / abs(max_drawdown)

if __name__ == "__main__":
    # Test case
    returns = [0.05, 0.03, -0.02, 0.04]
    drawdowns = [0.10, 0.08, 0.15, 0.05]
    assert calmar_ratio(returns, drawdowns) == 0.5
    print("PASS")
    returns = [0.05, 0.03, -0.02, 0.04]
    drawdowns = [-0.10, -0.08, -0.15, -0.05]
    assert calmar_ratio(returns, drawdowns) == float('inf')
    print("PASS")
    returns = [0.05, 0.03, -0.02, 0.04]
    drawdowns = [0.10, 0.08, 0.15, 0.05]
    assert calmar_ratio(returns, drawdowns) == 0.5
    print("PASS")
