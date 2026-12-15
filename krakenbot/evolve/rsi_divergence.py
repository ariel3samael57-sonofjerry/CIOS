"""Paper-only RSI divergence filter. Pure stdlib."""
import sys


def detect_rsi_divergence(prices, period=14):
    if len(prices) < period + 1:
        return False
    # stub: returns True on simple price/RSI sign mismatch
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    gains = [d if d > 0 else 0 for d in deltas]
    losses = [-d if d < 0 else 0 for d in deltas]
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    rs = avg_gain / avg_loss if avg_loss else 0
    rsi = 100 - (100 / (1 + rs))
    return (prices[-1] > prices[-2]) != (rsi > 50)


if __name__ == "__main__":
    print(detect_rsi_divergence([100, 101, 99]))
import sys
def rsi(closes, period=14):
    n = len(closes)
    if n < period:
        return [None] * n
    gains = [max(closes[i]-closes[i-1], 0) for i in range(1, period+1)]
    losses = [max(closes[i-1]-closes[i], 0) for i in range(1, period+1)]
    ag = sum(gains) / period
    al = sum(losses) / period
    out = [None] * period
    rs = ag / al if al else 0
    out.append(100.0 if al == 0 else 100 - 100 / (1 + rs))
    for i in range(period + 1, n):
        g = max(closes[i] - closes[i-1], 0)
        l = max(closes[i-1] - closes[i], 0)
        ag = (ag * (period-1) + g) / period
        al = (al * (period-1) + l) / period
        rs = ag / al if al else 0
        out.append(100.0 if al == 0 else 100 - 100 / (1 + rs))
    return out
def divergence(closes, rsis):
    if len(closes) < 2 or len(rsis) < 2: return 0
    if closes[-1] < closes[-2] and rsis[-1] > rsis[-2]: return 1
    if closes[-1] > closes[-2] and rsis[-1] < rsis[-2]: return 0
    return 0
if __name__ == "__main__":
    assert rsi([100]*15,14)[-1] == 100.0
    assert rsi(list(range(20,0,-1)),14)[-1] == 0.0
    assert divergence([10,9,8,7],[30,25,20,35]) == 1
    assert divergence([10,9,8,7],[35,30,25,20]) == 0
    print("PASS")
