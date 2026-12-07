def max_drawdown(returns):
    """Calculate the maximum drawdown of a series of returns."""
    peak = 1.0
    drawdown = 0.0
    for ret in returns:
        peak = max(peak * (1 + ret), peak)
        drawdown = max(drawdown, peak * (1 + ret) - 1)
    return drawdown

def calmar_ratio(returns):
    """Calculate the Calmar ratio of a series of returns."""
    total_return = (1 + sum(returns)) - 1
    max_dd = max_drawdown(returns)
    if max_dd == 0:
        return float('inf') if total_return > 0 else 0.0
    return total_return / max_dd

def fitness(returns, dd_penalty):
    """Calculate the fitness score considering drawdown penalty."""
    total_return = (1 + sum(returns)) - 1
    max_dd = max_drawdown(returns)
    return total_return - dd_penalty * max_dd

if __name__ == "__main__":
    assert abs(max_drawdown([0.10, -0.10]) - 0.10) < 1e-9
    assert abs(calmar_ratio([0.10, -0.10]) - float('inf')) < 1e-9
    assert abs(fitness([0.10, -0.10], 2.0) + 0.21) < 1e-9
    assert abs(calmar_ratio([0.05, 0.05]) - float('inf')) < 1e-9
    assert abs(fitness([0.05, 0.05], 2.0) - 0.1025) < 1e-9
    print("PASS")
