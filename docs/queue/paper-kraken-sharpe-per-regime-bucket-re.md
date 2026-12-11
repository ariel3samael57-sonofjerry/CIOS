# Paper Kraken Sharpe Per Regime Bucket Re

<!-- drafted by the CIOS dev queue (job #6685, model tier large); merged on green CI, reported -->
## Paper Kraken: Sharpe per regime bucket report

Paper Kraken provides a paper-only performance breakdown of trading strategies under different market regimes. The implementation draws from kernel/paper_kraken.c for trade counting, kernel/paper_regime.c for ADX threshold logic, and kernel/paper_fitness.c for base fitness calculations. Related modules include kernel/paper_risk.c for Kelly variants, kernel/paper_position_manager.c for profit scaling, and kernel/paper_mae.c for mean absolute error tracking. All execution stays on testnet or simulated data with no mainnet access, real wallets, or live orders permitted.

The report buckets Sharpe ratios by regime signals generated from ADX values. Fitness weights incorporate turnover penalties and expected shortfall metrics from supporting files such as kernel/fitness_es_tail.c. Output remains additive only and follows CI green requirements before any merge. Tests exercise the regime bucketing path and confirm failure without the core logic changes. The approach uses the specified model fallback chain for generation while keeping total length minimal and focused on verifiable paper metrics.
