# Paper Kraken History Study Of 2026 Q1 Et

<!-- drafted by the CIOS dev queue (job #9274, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of 2026-Q1 ETH/BTC ratio volatility

This section covers paper-only correlation and regime analysis for the 2026-Q1 ETH/BTC ratio volatility. The study relies on kernel components that implement backtesting, regime detection, and risk checks without any mainnet activity or live keys. Files such as kernel/paper_kraken.c and kernel/paper_kraken_backtest.c supply walk-forward stability and session filtering logic. Kernel/paper_backtest.c provides mean-reversion patterns on alt pairs. Kernel/paper_regime.c supplies an ADX threshold check for regime shifts. Kernel/paper_risk.c adds correlation limits between positions. These modules together enable replay of historical ratio moves inside the kernel scheduler. The analysis records volatility clusters and cross-asset correlations using only test vectors and fixed-point fitness scores. Output remains confined to paper metrics such as drawdown and stability windows. All runs stay inside the documented CIOS test harness and respect the t3.micro load guard.
