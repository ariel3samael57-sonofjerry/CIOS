# Paper Kraken Study Of Overnight Gap Impa

<!-- drafted by the CIOS dev queue (job #4326, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap impact on mean-reversion candidates

This paper-only historical data study examines how overnight price gaps affect mean-reversion candidate selection on Kraken exchange records. The analysis uses 30-day rolling windows drawn from archived tick data and focuses on statistical properties of gap size, subsequent reversion speed, and drawdown exposure. All work stays within test harnesses and simulated environments. No live orders, real wallets, or mainnet connections are involved at any stage.

The workflow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution when needed. Each run records gap statistics, filters candidates by volatility regime, and logs performance metrics without altering production files. Results feed into existing paper backtest modules that already enforce the same constraints. Output remains limited to summary tables and plain-text observations that fit within the documented word budget. Changes stay additive, small, and verifiable before any local commit.
