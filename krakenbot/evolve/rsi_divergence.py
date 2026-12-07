#!/usr/bin/env python3

# RSI Divergence Detector

def calculate_rsi(prices, period=14):
    delta = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    gain = [max(d, 0) for d in delta]
    loss = [-min(d, 0) for d in delta]
    avg_gain = [sum(gain[:i+1]) / (i+1) for i in range(len(gain))]
    avg_loss = [sum(loss[:i+1]) / (i+1) for i in range(len(loss))]
    rs = [avg_gain[i] / avg_loss[i] for i in range(len(avg_loss))]
    rsi = [100 - (100 / (1 + rs[i])) for i in range(len(rs))]
    return rsi[period:]

def detect_divergence(rsi, price_trend):
    divergence_points = []
    for i in range(2, len(rsi)):
        if (rsi[i] < rsi[i-1] < rsi[i-2] and price_trend[i] > price_trend[i-1] > price_trend[i-2]):
            divergence_points.append((i, "bullish"))
        elif (rsi[i] > rsi[i-1] > rsi[i-2] and price_trend[i] < price_trend[i-1] < price_trend[i-2]):
            divergence_points.append((i, "bearish"))
    return divergence_points

if __name__ == "__main__":
    prices = [100, 102, 101, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115]
    rsi = calculate_rsi(prices)
    price_trend = [1, 1, -1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    divergences = detect_divergence(rsi, price_trend)
    assert divergences == [(7, 'bullish')]
    print("PASS: Detected bullish divergence at index 7")
