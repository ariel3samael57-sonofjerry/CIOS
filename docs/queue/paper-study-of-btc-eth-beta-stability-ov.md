# Paper Study Of Btc Eth Beta Stability Ov

<!-- drafted by the CIOS dev queue (job #7608, model tier large); merged on green CI, reported -->
## Paper study of BTC/ETH beta stability over 2025

This section records a paper-only examination of BTC/ETH beta stability using 2025 historical metrics. All work stays within testnet bounds and employs CIOS kernel components for computation. The cios-model processes data through a fallback sequence of gemini, groq, openrouter, and local execution. Inputs draw from paper_backtest, paper_fitness, and evolve modules to compute multi-objective scores without live execution paths.

Metrics include profit factor, maximum drawdown, and regime-adjusted beta derived from walkforward and monte_carlo routines. Each run records fixed-point fitness values and applies paper_risk and paper_position_manager logic for sizing. Output logs feed into journal and observe structures for traceability. Tests verify that beta remains within defined bands across volatility regimes. Host gate checks confirm CI status before any merge. Evidence consists of test logs and the exact diff that introduced the required logic. The study produces no mainnet activity or external keys.
