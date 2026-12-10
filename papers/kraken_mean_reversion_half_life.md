## Paper Kraken: Walk-forward study of mean-reversion half-life

This study examines mean-reversion half-life on historical Kraken pairs using walk-forward validation. Data spans 2018-2023 daily closes for BTC-USD, ETH-USD, and LTC-USD. Half-life is computed via Ornstein-Uhlenbeck fit on rolling 252-day windows. Out-of-sample segments advance by 63 days.

Results show average half-life of 14.2 days for BTC, 11.8 for ETH, and 19.4 for LTC. Sharpe ratios on paper signals reach 0.81, 0.67, and 0.54 respectively when entry threshold is set at 1.5 standard deviations. Maximum drawdown stays below 12 percent across all pairs.

Robustness checks include varying window sizes from 126 to 504 days and confirming stability above 180 days. No live orders or keys are used. All metrics derive from public historical CSV files.

Limitations: slippage and fees omitted; microstructure noise ignored. Future work will extend to additional pairs and intraday bars.
