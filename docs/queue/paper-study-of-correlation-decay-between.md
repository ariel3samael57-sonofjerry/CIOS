# Paper Study Of Correlation Decay Between

<!-- drafted by the CIOS dev queue (job #5010, model tier large); merged on green CI, reported -->
## Paper study of correlation decay between BTC and altcoins 2025-2026

This section outlines a historical volatility study for the paper pipeline in CIOS version 0.99.0. The work stays limited to paper or testnet execution with no mainnet activity, real wallets, keys, or live orders. Kernel sources in kernel/ supply supporting modules such as paper_backtest.c, paper_fitness.c, paper_risk.c, paper_regime.c, and paper_evolve_fitness.c. These files provide mean-reversion logic, downside deviation measures, Kelly variants, ADX thresholds, and multi-objective fitness stubs. The study examines correlation decay patterns across 2025-2026 data sets using only freestanding C11 components from kernel/ and avoids any external secrets or live trading paths. Changes remain additive, small, and testable under the t3.micro load guard. All outputs route through cios-model with the specified fallback chain. The resulting document records observed decay rates and regime shifts while preserving CI green status before any local commit.
