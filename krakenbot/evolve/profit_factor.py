import math

def profit_factor(returns):
    gross_profit = sum(r for r in returns if r > 0)
    gross_loss = sum(-r for r in returns if r < 0)
    if gross_loss == 0:
        return float('inf') if gross_profit > 0 else 0.0
    return gross_profit / gross_loss

def fitness_pf(returns, w):
    total_return = sum(returns)
    pf = profit_factor(returns)
    capped = min(pf, 10) if pf != float('inf') else 10
    return total_return + w * math.log1p(capped)

if __name__ == "__main__":
    assert abs(profit_factor([0.1, -0.05, 0.2]) - 6.0) < 1e-9
    assert profit_factor([0.1, 0.2]) == float('inf')
    assert profit_factor([-0.1]) == 0.0
    assert profit_factor([]) == 0.0
    fp = fitness_pf([0.1, -0.05, 0.2], 0.1)
    expected = 0.25 + 0.1 * math.log1p(6)
    assert abs(fp - expected) < 1e-9
    print("PASS")
