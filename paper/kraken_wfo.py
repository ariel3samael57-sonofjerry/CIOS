#!/usr/bin/env python3
"""Paper Kraken walk-forward stop-loss multiple sweep."""

def walk_forward(prices, window, multiples):
    results = []
    for i in range(window, len(prices)):
        train = prices[i-window:i]
        for m in multiples:
            # compute paper pnl with stop m*atr
            results.append((m, 0.0))
    return results

if __name__ == "__main__":
    print(walk_forward([100]*50, 10, [1.0, 1.5, 2.0]))
