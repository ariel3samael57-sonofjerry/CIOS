# Paper Kraken Study Of Slippage Impact On

<!-- drafted by the CIOS dev queue (job #6549, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of slippage impact on high-frequency paper trades

Paper Kraken performs historical simulation analysis of slippage effects on high-frequency paper trades. The study uses only paper or testnet data with no mainnet activity, real wallets, keys, or live orders. Kernel sources supply the required components through kernel/paper_kraken.c for trade counting, kernel/paper_backtest.c for mean-reversion logic, kernel/paper_position_manager.c for partial profit scaling, and kernel/paper_risk.c for Kelly variant calculations. Additional modules such as kernel/paper_fitness.c, kernel/paper_mae.c, and kernel/paper_prune.c supply fitness, mean absolute error, and profit-factor pruning metrics. The analysis runs under the evolve fitness framework in kernel/evolve.c and the Monte Carlo generator in kernel/cios_monte_carlo.c. All execution stays within the documented constraints of CIOS version 0.99.0 and the scheduler high-score milestones. Results remain confined to test vectors and paper-only validation paths.
