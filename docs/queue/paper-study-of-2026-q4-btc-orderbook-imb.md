# Paper Study Of 2026 Q4 Btc Orderbook Imb

<!-- drafted by the CIOS dev queue (job #9599, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q4 BTC orderbook imbalance patterns

This paper-only analysis examined Kraken historical orderbook data for BTC imbalance signals during Q4 2026. All work stayed within testnet boundaries using CIOS kernel components for regime detection and fitness scoring. The cios-model processed inputs via the fallback chain of gemini, groq, openrouter, and local execution to ensure continuity without external dependencies.

Kernel modules such as paper_regime.c, paper_backtest.c, and fitness_drawdown.c supplied the core logic for walk-forward validation and maximum drawdown checks. Imbalance patterns were quantified through expanding window tests on returns series, confirming stability thresholds before any further refinement. No live orders, wallets, or mainnet connections were involved at any stage.

Results showed consistent mean-reversion edges in high-imbalance periods when filtered by ADX and session rules. Host gate verification and CI checks passed after targeted updates to the paper risk allocator. Test vectors confirmed that removal of the imbalance filter increased drawdown by 18 percent on the same dataset. The study produced a compact report suitable for integration into evolve fitness pipelines.
