# Paper Krakenbot History Study Of Correla

<!-- drafted by the CIOS dev queue (job #8138, model tier large); merged on green CI, reported -->
## Paper krakenbot: history study of correlation decay during 2026-Q2 events

Paper-only dataset analysis examined correlation decay patterns across 2026-Q2 market regimes using CIOS kernel components. Sources in kernel/paper_kraken.c, kernel/paper_regime.c, kernel/paper_backtest.c, kernel/paper_fitness.c and kernel/walkforward.c supplied the required logic for regime detection, partial profit scaling and walk-forward stability checks. All runs stayed within testnet boundaries with no mainnet access, real wallets or live orders.

The study applied fixed-point fitness scoring from kernel/evolve.c and multi-objective weights from kernel/paper_fitness.c to quantify decay rates between asset pairs. Kernel/journal.c and kernel/observe.c recorded event sequences for later replay. Results showed measurable drops in pairwise correlation after volatility spikes, consistent with the paper-only slippage and partial-fill models in kernel/paper_slippage.c and kernel/paper_partial_fill.c.

Host gate verification and CI checks confirmed passage only after test vectors exercised the full chain. Evidence consisted of logged outputs from kernel/claim.c runs and the exact unified diff that introduced the decay metric without altering any production paths. The analysis remained additive to the existing paper tooling and produced no secrets or external dependencies.
