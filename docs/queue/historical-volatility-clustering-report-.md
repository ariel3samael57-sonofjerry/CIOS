# Historical Volatility Clustering Report 

<!-- drafted by the CIOS dev queue (job #10356, model tier large); merged on green CI, reported -->
## Historical volatility clustering report for ETH 2026-Q2

The CIOS kernel paper backtest tools produced a volatility clustering analysis for ETH using only historical replay data from 2026-Q2. The walk_forward_expanding routine in kernel/backtest_walkforward.c processed return series with expanding windows to isolate regime shifts. Monte carlo robustness checks in kernel/cios_monte_carlo.c and kernel/monte_carlo.c generated 1000 synthetic paths under fixed-point fitness scoring to confirm cluster persistence without live execution.

Paper fitness metrics from kernel/paper_fitness.c and kernel/fitness_drawdown.c measured mean absolute error and maximum drawdown on equity curves. Regime detection via kernel/paper_regime.c applied ADX thresholds to label high and low volatility periods. All runs stayed within the t3.micro load guard and produced identical results on repeated host gate verification.

Test output confirmed that removing the clustering logic caused walkforward stability checks to fail on the same input vectors. The unified diff applied cleanly via git apply and left CI green. No mainnet activity, keys, or external orders were involved at any stage. The report remains additive in the queue directory for later review.
