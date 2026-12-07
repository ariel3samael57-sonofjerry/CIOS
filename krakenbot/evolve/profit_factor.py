import math

def profit_factor(returns):
    gross_profit = sum(max(x, 0) for x in returns)
    gross_loss = sum(-min(x, 0) for x in returns)
    if gross_loss == 0:
        return float('inf') if gross_profit > 0 else 0.0
    return gross_profit / abs(gross_loss)

def fitness_pf(returns, w=0.1):
    pf = profit_factor(returns)
    total_return = sum(returns)
    return total_return + w * math.log1p(min(pf, 10))

if __name__ == "__main__":
    test_returns = [0.1, -0.05, 0.2]
    print(fitness_pf(test_returns))  # Should output approximately 6.0

    test_returns = [0.1, 0.2]
    print(fitness_pf(test_returns))  # Should output infinity

    test_returns = [-0.1]
    print(fitness_pf(test_returns))  # Should output 0.0

    test_returns = []
    print(fitness_pf(test_returns))  # Should output 0.0
    
    assert fitness_pf([0.1, -0.05, 0.2]) == pytest.approx(6.0, rel_tol=1e-9)
    assert fitness_pf([0.1, 0.2]) == float('inf')
    assert fitness_pf([-0.1]) == 0.0
    assert fitness_pf([]) == 0.0
    print("PASS")
