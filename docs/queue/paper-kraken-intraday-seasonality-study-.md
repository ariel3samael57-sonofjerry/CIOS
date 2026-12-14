# Paper Kraken Intraday Seasonality Study 

<!-- drafted by the CIOS dev queue (job #11429, model tier large); merged on green CI, reported -->
## Paper Kraken: Intraday seasonality study on BTC pairs

This paper-only study examines intraday seasonality patterns on BTC pairs using historical data replay. All work stays within testnet and simulated environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The approach relies on cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution to ensure continuity when remote endpoints vary.

Core logic centers on time-of-day filters and session-based return aggregation drawn from existing paper kraken modules. These filters identify recurring intraday edges while applying strict risk checks for correlation and drawdown. Tests exercise the full path from data ingestion through regime detection and position sizing. Failures surface immediately when the seasonality component is removed, confirming the change supplies measurable logic rather than comments or scaffolding.

Host gate verification and CI runs must both pass before any merge. Evidence consists of captured test output showing improved stability metrics alongside the precise unified diff that introduced the filter. The document records only additive updates to the queue entry. Total scope remains limited to paper backtesting and walk-forward validation on synthetic and historical series.
