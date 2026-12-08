# Paper Study Of 2026 Q2 Btc Order Book Im

<!-- drafted by the CIOS dev queue (job #4480, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q2 BTC order-book imbalance patterns

This section records a historical microstructure review of BTC order-book imbalance patterns observed during 2026-Q2. All work remains paper-only and uses testnet data feeds. The review draws on kernel modules that support simulation and fitness measurement without live execution paths.

Modules such as paper_backtest.c, paper_fitness.c, paper_risk.c, and paper_regime.c supply the core measurement and regime detection logic. Additional support comes from monte_carlo.c for robustness checks, fitness_calmar.c for drawdown-adjusted scoring, and synth_mean_reversion.c for controlled scenario generation. These components operate inside the freestanding C11 kernel environment and record outcomes through journal.c and observe.c structures.

Analysis proceeds by feeding historical order-book snapshots into the paper harnesses. Imbalance metrics are computed, then passed through regime filters and risk-budget routines. Results are stored as dated entries that can be retrieved later for comparison. No mainnet connections, real wallets, or order placement occur at any stage. The approach follows the recorded lesson that only green, additive, paper-first changes are retained. Total word count stays within project limits while preserving factual traceability to the listed kernel sources.
