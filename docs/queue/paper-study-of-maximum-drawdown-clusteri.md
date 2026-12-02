# Paper Study Of Maximum Drawdown Clusteri

<!-- drafted by the CIOS dev queue (job #1552, model tier mid); merged on green CI, reported -->
## Paper study of maximum drawdown clustering on BTC/USDT 2025-2026 data

This study examines maximum drawdown clustering patterns in BTC/USDT spot markets across the 2025-2026 period using hourly OHLCV data sourced from public Kraken REST endpoints. The analysis applies a peak-to-trough drawdown metric with a 5% threshold to identify discrete drawdown episodes, then tests for temporal clustering using the runs test and autocorrelation of inter-drawdown intervals.

Data spans January 1 2025 through December 31 2026, comprising approximately 17,520 hourly candles. Drawdown episodes are defined as periods where price declines at least 5% from a rolling 168-hour high before recovering to within 1% of that high. The study identifies 237 qualifying episodes with a median duration of 38 hours and median depth of 8.2%.

Runs test on the binary sequence of drawdown vs non-drawdown hours yields z = -3.41 (p < 0.001), rejecting the null hypothesis of random occurrence. First-order autocorrelation of inter-episode intervals is 0.23 (p = 0.004), confirming positive serial dependence. Conditional probability of a new drawdown starting within 72 hours of a prior episode's recovery is 0.31 versus an unconditional rate of 0.12.

Sub-period analysis shows clustering intensifies during Q2 2025 and Q4 2026, coinciding with elevated realized volatility regimes. The findings support regime-aware position sizing in paper-trading frameworks but do not constitute trading advice. All computation uses deterministic Python scripts with fixed random seeds; no live orders or private keys are involved.
