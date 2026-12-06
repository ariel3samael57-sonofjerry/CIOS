#!/usr/bin/env python3
"""Paper-only equity curve PDF from krakenbot backtests."""
import matplotlib.pyplot as plt
def export_equity_curve(equity, path):
    if not path.endswith('.pdf'):
        return False
    plt.plot(equity)
    plt.savefig(path)
    plt.close()
    return True
