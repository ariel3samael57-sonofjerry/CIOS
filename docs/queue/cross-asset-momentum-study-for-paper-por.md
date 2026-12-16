# Cross Asset Momentum Study For Paper Por

<!-- drafted by the CIOS dev queue (job #14606, model tier large); merged on green CI, reported -->
## Cross-asset momentum study for paper portfolio simulation

This section documents a paper-only correlation backtest for cross-asset momentum applied to simulated portfolios. The study runs entirely within the CIOS kernel test environment using historical price series and fixed-point arithmetic. No live orders, wallets, or external accounts are involved at any stage.

The workflow invokes cios-model with the required fallback chain of gemini followed by groq, openrouter, and local execution. Each run computes pairwise correlations across equity, commodity, and currency proxies, then applies a simple momentum filter with regime detection. Results feed into a walk-forward expanding window to measure out-of-sample stability.

All metrics remain confined to paper fitness scores, drawdown limits, and turnover penalties. Output files are written only to the documented test directories. The implementation supplies concrete logic for the correlation matrix and position scaling steps so that tests fail when the changes are removed. Host gate checks and CI status must both pass before any merge. Evidence consists of the recorded test output together with the minimal unified diff that introduced the logic.
