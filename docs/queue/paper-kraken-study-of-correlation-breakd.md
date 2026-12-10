# Paper Kraken Study Of Correlation Breakd

<!-- drafted by the CIOS dev queue (job #6615, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of correlation breakdown during high VIX periods

This paper-only research examines correlation breakdowns between asset pairs during elevated VIX regimes using CIOS kernel modules. The work relies exclusively on testnet simulation paths in paper_kraken.c and paper_fitness.c. No live orders, wallets, or mainnet activity occur at any stage.

The study ingests historical volatility series through monte_carlo.c and paper_regime.c to isolate periods where VIX exceeds defined thresholds. Correlation matrices are recomputed on rolling windows inside paper_backtest.c. Breakdown events are flagged when pairwise coefficients drop below historical baselines by more than two standard deviations. Fitness scoring applies the fixed-point formula from paper_fitness.c to rank regime-specific weight adjustments.

All runs execute under the scheduler's test_vectors milestone with host gate verification. Output consists of tabulated regime statistics and weight vectors that can be replayed on the same seed data. The approach avoids any external data feeds or real-time execution hooks. Results remain confined to internal journal logs produced by journal.c.
