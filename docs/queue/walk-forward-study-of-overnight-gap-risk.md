# Walk Forward Study Of Overnight Gap Risk

<!-- drafted by the CIOS dev queue (job #2858, model tier mid); merged on green CI, reported -->
## Walk-forward study of overnight gap risk on paper strategies

This document records a historical paper analysis of overnight gap risk applied to paper strategies. All work stays within testnet and simulated records. No mainnet activity, real wallets, or live orders occur at any stage.

The study runs under cios-model with the ordered fallback chain of gemini, then groq, then openrouter, and local execution last. It draws on walkforward_anchor for anchor-date scheduling and paper_backtest for mean-reversion sequences. Additional inputs come from paper_risk_correlation_limit, calmar_weight, and monte_carlo_robustness routines already present in the kernel sources.

Each walk-forward window measures gap exposure on prior periods only. Metrics update fitness scores and risk limits without altering existing files. Documentation remains additive. Results stay confined to paper records and feed later scheduler decisions under the same constraints.
