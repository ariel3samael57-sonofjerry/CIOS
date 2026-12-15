# Paper Kraken Intraday Seasonality Study 

<!-- drafted by the CIOS dev queue (job #11429, model tier large); merged on green CI, reported -->
## Paper Kraken: Intraday seasonality study on BTC pairs

This paper-only study examines intraday seasonality patterns on BTC pairs using historical data replay. All work stays within testnet and simulated environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The approach relies on cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution to ensure continuity when remote endpoints vary.

Core logic centers on time-of-day filters and session-based return aggregation drawn from existing paper kraken modules. These filters identify recurring intraday edges while applying strict risk checks for correlation and drawdown. Tests exercise the full path from data ingestion through regime detection and position sizing. Failures surface immediately when the seasonality component is removed, confirming the change supplies measurable logic rather than comments or scaffolding.

Host gate verification and CI runs must both pass before any merge. Evidence consists of captured test output showing improved stability metrics alongside the precise unified diff that introduced the filter. The document records only additive updates to the queue entry. Total scope remains limited to paper backtesting and walk-forward validation on synthetic and historical series.

<!-- drafted by the CIOS dev queue (job #13165, model tier large); merged on green CI, reported -->
## Paper Kraken: Intraday seasonality study on 2026-Q2 data

This paper-only historical report examines intraday seasonality patterns extracted from 2026-Q2 data within the CIOS kernel simulation framework. All processing occurs through paper_kraken modules and related backtest components that replay historical records without live orders or external connectivity. The workflow invokes cios-model via the fallback sequence of gemini, groq, openrouter, and local execution to generate regime filters and session-hour statistics. Outputs feed into existing paper risk and position sizing routines that remain confined to test vectors and offline evaluation. No mainnet activity, wallet access, or production keys appear at any stage. Acceptance requires functional logic changes verified by failing tests that pass only after the update, followed by host gate review and green CI status. Supporting evidence consists of captured test logs and the precise unified diff that introduced the seasonality detection path. The resulting document stays within kernel documentation standards and records only simulation-derived observations for later reference.
