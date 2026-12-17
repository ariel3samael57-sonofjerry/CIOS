# Paper Study Of Eth Funding Rate Mean Rev

<!-- drafted by the CIOS dev queue (job #14980, model tier large); merged on green CI, reported -->
## Paper study of ETH funding rate mean reversion patterns

This section outlines a historical data study of ETH funding rate mean reversion patterns. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. The study employs the cios-model with an explicit fallback chain of gemini followed by groq, then openrouter, and finally local execution when needed.

Existing kernel modules supply the required simulation primitives. Components such as paper_fitness, paper_risk, paper_slope_filter, and walkforward supply the core logic for regime detection and position sizing under controlled conditions. The analysis draws on replayed historical series to measure reversion frequency, drawdown exposure, and fitness under varying volatility regimes.

Acceptance requires executable logic inside the target module rather than stubs or comments alone. Tests must demonstrate failure before the change and success afterward. Host gate verification plus green CI status supply the final evidence through captured test output and the corresponding unified diff. All steps follow additive drive rules and avoid any overwrite of prior files.
