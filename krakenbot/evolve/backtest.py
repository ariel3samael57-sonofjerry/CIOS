import math


def fitness(m):
    """
    Calculate risk-adjusted fitness for a paper trading strategy.
    
    Args:
        m: dict containing:
            - 'returns': list of per-period returns
            - 'max_drawdown': float, maximum drawdown (positive value)
            - 'num_trades': int, total number of trades
    
    Returns:
        float: fitness score (higher is better)
    """
    returns = m.get('returns', [])
    max_dd = m.get('max_drawdown', 0.0)
    num_trades = m.get('num_trades', 0)
    
    if not returns or len(returns) < 2:
        return -100.0
    
    # Calculate Sharpe ratio (annualized, assuming 252 trading periods)
    mean_ret = sum(returns) / len(returns)
    variance = sum((r - mean_ret) ** 2 for r in returns) / (len(returns) - 1)
    std_ret = math.sqrt(variance) if variance > 0 else 0.0
    
    if std_ret == 0:
        sharpe = 0.0
    else:
        sharpe = (mean_ret / std_ret) * math.sqrt(252)
    
    # Calculate Sortino ratio (downside deviation)
    downside_returns = [r for r in returns if r < 0]
    if downside_returns:
        downside_var = sum(r ** 2 for r in downside_returns) / len(downside_returns)
        downside_std = math.sqrt(downside_var)
        if downside_std > 0:
            sortino = (mean_ret / downside_std) * math.sqrt(252)
        else:
            sortino = 0.0
    else:
        sortino = sharpe  # No downside risk
    
    # Risk-adjusted score: Sharpe/Sortino minus 20x max drawdown
    base_score = (sharpe + sortino) / 2.0 - 20.0 * max_dd
    
    # Trade count penalty: penalize excessive trading
    trade_penalty = 0.01 * max(0, num_trades - 100)
    
    return base_score - trade_penalty
