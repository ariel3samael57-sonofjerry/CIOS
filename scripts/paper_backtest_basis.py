#!/usr/bin/env python3
def mean_reversion_backtest(basis, window=20, threshold=1.5):
    if len(basis) < window:
        return 0.0
    spreads = list(basis)
    means = []
    stds = []
    for i in range(len(spreads) - window + 1):
        w = spreads[i:i+window]
        m = sum(w) / window
        means.append(m)
        var = sum((x - m) ** 2 for x in w) / window
        stds.append(var ** 0.5)
    zscores = [(spreads[i+window-1] - means[i]) / (stds[i] + 1e-9) for i in range(len(means))]
    pnl = 0.0
    position = 0
    entry = 0.0
    for i in range(len(zscores)):
        if position == 0 and zscores[i] > threshold:
            position = -1
            entry = spreads[i+window-1]
        elif position == 0 and zscores[i] < -threshold:
            position = 1
            entry = spreads[i+window-1]
        elif position == 1 and zscores[i] > 0:
            pnl += spreads[i+window-1] - entry
            position = 0
        elif position == -1 and zscores[i] < 0:
            pnl += entry - spreads[i+window-1]
            position = 0
    return pnl

if __name__ == "__main__":
    synthetic_basis = [0.0]
    for _ in range(99):
        synthetic_basis.append(synthetic_basis[-1] + 0.1)
    print(mean_reversion_backtest(synthetic_basis))
