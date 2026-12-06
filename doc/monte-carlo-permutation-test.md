## Paper-only Monte Carlo Permutation Test for Strategy Robustness

This method evaluates trading strategy robustness strictly on historical paper backtest outputs. It generates a null distribution by permuting trade sequences or periodic returns from those outputs, then recomputes metrics such as Sharpe ratio, maximum drawdown, and total return for each permutation. The original metric is compared against the resulting empirical distribution to derive a p-value indicating whether observed performance likely arose by chance.

All processing uses only archived paper results or testnet logs. No mainnet activity, real wallets, or live orders occur at any stage. Permutations preserve the original number of trades and holding periods while randomizing order or signs to break temporal dependencies. At least one thousand permutations are recommended for stable p-value estimates. Results feed into further paper validation only.

Implementation remains in freestanding C11 targeting x86_64, aarch64, and riscv64. Input data arrives as plain text files containing timestamped equity curves or trade lists. Output consists of summary statistics and a single p-value per metric. The procedure supports the CIOS scheduler under the test_vectors milestone and avoids any external network calls beyond the allowed model fallback chain.
