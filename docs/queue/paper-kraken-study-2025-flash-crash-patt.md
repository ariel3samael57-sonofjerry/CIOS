# Paper Kraken Study 2025 Flash Crash Patt

<!-- drafted by the CIOS dev queue (job #11669, model tier large); merged on green CI, reported -->
## Paper Kraken: Study 2025 flash-crash patterns on ETH/USDT historical data

This paper-only report examines flash-crash patterns in ETH/USDT historical data using CIOS kernel components. Analysis relies on paper_kraken.c, paper_kraken_backtest.c, paper_drawdown.c, and paper_risk.c for regime detection and drawdown checks. All processing stays within test vectors and walk-forward routines that operate on static datasets. No live orders, wallets, or mainnet connections occur at any stage. The study applies fixed-point fitness scoring from evolve.c to quantify volatility spikes and recovery times across 2025 sample periods. Results feed into monte_carlo.c for robustness verification without external data feeds. Kernel journal.c records each step for audit. The approach follows additive documentation rules and requires green CI before any merge. Historical replay confirms pattern stability only on archived traces.
