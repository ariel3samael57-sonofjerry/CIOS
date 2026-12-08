#!/usr/bin/env python3
"""Walk-forward rolling Sharpe surface plotter (paper only)."""
import numpy as np
import matplotlib.pyplot as plt

def rolling_sharpe(returns, window=20):
    mu = np.convolve(returns, np.ones(window)/window, mode='valid')
    sigma = np.array([np.std(returns[i:i+window]) for i in range(len(returns)-window+1)])
    return mu / (sigma + 1e-12)

def walkforward_surface(returns, windows):
    surf = np.vstack([rolling_sharpe(returns, w) for w in windows])
    plt.imshow(surf, aspect='auto', cmap='viridis')
    plt.colorbar(label='Sharpe')
    plt.savefig('sharpe_surface.png')
    return surf
