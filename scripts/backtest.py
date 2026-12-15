def dual_rsi_filter(prices, period=14):
    deltas = [prices[i+1] - prices[i] for i in range(len(prices)-1)]
    gains = [max(d, 0) for d in deltas]
    losses = [max(-d, 0) for d in deltas]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    rsi = [100 - 100 / (1 + avg_gain / avg_loss) if avg_loss else 100]
    for i in range(period, len(deltas)):
        avg_gain = (avg_gain * (period-1) + gains[i]) / period
        avg_loss = (avg_loss * (period-1) + losses[i]) / period
        rsi.append(100 - 100 / (1 + avg_gain / avg_loss) if avg_loss else 100)
    return [r > 70 or r < 30 for r in rsi]

def walk_forward(prices):
    signals = dual_rsi_filter(prices)
    return sum(1 for s in signals if s) / len(signals) if signals else 0.0  # paper only
