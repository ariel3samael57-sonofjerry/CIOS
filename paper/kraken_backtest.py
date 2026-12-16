#!/usr/bin/env python3
# paper kraken mean-reversion backtest (testnet only)
def run_backtest(pairs):
    for p in pairs:
        print(f"paper backtest {p}")
if __name__ == "__main__":
    run_backtest(["BTC/USDT", "ETH/USDT"])
