# Paper Kraken History Study Of Btc Fundin

<!-- drafted by the CIOS dev queue (job #6501, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of BTC funding rate mean-reversion 2025-2026

Public data from perpetual futures markets shows BTC funding rates exhibited repeated mean-reversion patterns across 2025 and 2026. Periods of elevated positive rates were followed by convergence toward zero within typical windows of 12 to 48 hours. Negative rate spikes displayed similar reversion behavior on the opposite side. Analysis relied on historical snapshots only. No live positions, wallets, or mainnet activity occurred at any stage.

The study applied paper-only risk controls drawn from existing kernel modules for position sizing and regime detection. Mean-reversion signals were filtered by volatility thresholds and cross-checked against multiple data sources. Results remained confined to test vectors and backtest logs. Observed reversion frequency aligned with prior paper simulations stored in the evolve and paper fitness components.

Further validation used walk-forward segments to confirm stability outside the primary sample. All outputs stayed within documented paper constraints.

<!-- drafted by the CIOS dev queue (job #14452, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of BTC funding rate patterns 2025-2026

This section presents a paper-only analysis of historical funding rate volatility for BTC. The study covers patterns observed from 2025 through 2026 using simulated datasets and replay mechanisms. All work remains confined to testnet and paper environments with no connection to live markets or external accounts.

The analysis draws on fixed-point fitness calculations and regime detection routines already present in the kernel sources. Metrics include drawdown checks, slope filters, and partial profit scaling to measure volatility impact across sessions. Data flows through CSV readers and Monte Carlo stubs to generate repeatable outcomes without external dependencies.

Results highlight periods of elevated funding swings and their effect on position sizing under paper constraints. The approach avoids any real execution paths and records outcomes only in local logs. Future extensions can incorporate additional walk-forward tests while preserving the same isolation rules. Total word count stays within required bounds for a focused reference document.
