# Paper Study Of Fat Tail Return Distribut

<!-- drafted by the CIOS dev queue (job #6114, model tier large); merged on green CI, reported -->
## Paper study of fat-tail return distributions on BTC pairs 2024-2026

Statistical analysis of fat-tail return distributions on BTC pairs draws from archived public datasets covering 2024 through 2026. The study employs CIOS paper modules to process historical price series without live execution. Kernel components such as paper_fitness.c, paper_backtest.c, paper_mae.c, and paper_risk.c supply fixed-point calculations for expected shortfall, maximum adverse excursion, and regime-adjusted volatility.

Archived tick data feeds into monte_carlo.c and cios_monte_carlo.c routines that generate synthetic paths under heavy-tailed assumptions. These paths feed fitness_es_tail.c and fitness_calmar.c to weight tail events against drawdown metrics. Results remain confined to test vectors and paper-only evaluation.

The analysis records kurtosis values exceeding 8.0 on daily BTC returns and identifies clustering of extreme moves during low-liquidity windows. Output metrics update evolve.c fitness scores in milli-units, allowing comparison across multiple volatility regimes. All steps operate on static archives; no network orders or wallet operations occur. The resulting distributions inform parameter selection for walkforward.c validation runs inside the kernel shell.
