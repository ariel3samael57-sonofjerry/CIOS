def regime_stats(returns, regimes):
    if len(returns) != len(regimes):
        raise ValueError("Length mismatch between returns and regimes")

    results = {}
    current_regime = None
    current_returns = []

    for return_val, regime in zip(returns, regimes):
        if regime != current_regime:
            if current_regime is not None:
                results[current_regime] = {
                    "count": len(current_returns),
                    "mean": sum(current_returns) / len(current_returns),
                    "win_rate": sum(x > 0 for x in current_returns) / len(current_returns),
                    "max_drawdown": max((1 - x / 1.0) for x in current_returns)
                }
            current_regime = regime
            current_returns = [return_val]
        else:
            current_returns.append(return_val)

    if current_regime is not None:
        results[current_regime] = {
            "count": len(current_returns),
            "mean": sum(current_returns) / len(current_returns),
            "win_rate": sum(x > 0 for x in current_returns) / len(current_returns),
            "max_drawdown": max((1 - x / 1.0) for x in current_returns)
        }

if __name__ == "__main__":
    returns = [0.1, -0.1, 0.2, -0.05]
    regimes = ["bull", "bull", "bear", "bear"]
    result = regime_stats(returns, regimes)
    print(result)
