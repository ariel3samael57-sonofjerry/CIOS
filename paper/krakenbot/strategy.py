def rsi_divergence_filter(prices, rsi):
    if len(prices) != len(rsi) or len(prices) < 2:
        return []
    divs = []
    for i in range(1, len(prices)):
        if prices[i] > prices[i-1] and rsi[i] < rsi[i-1]:
            divs.append((i, -1))
        elif prices[i] < prices[i-1] and rsi[i] > rsi[i-1]:
            divs.append((i, 1))
    return divs
