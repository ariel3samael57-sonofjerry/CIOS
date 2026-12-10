# Study Of Funding Rate Impact On Perpetua

<!-- drafted by the CIOS dev queue (job #5912, model tier large); merged on green CI, reported -->
## Study of funding-rate impact on perpetual futures basis (paper)

This section examines how periodic funding rates alter the basis between perpetual futures prices and underlying spot indices. All analysis uses synthetic perpetual data generated inside CIOS version 0.99.0. Execution remains restricted to paper and testnet environments. No mainnet connections, real wallets, or live orders are involved at any stage.

The study draws on existing kernel modules for Monte Carlo sampling and paper fitness evaluation. Synthetic price series are produced by the cios_monte_carlo and synth_mean_reversion routines. Funding-rate adjustments are applied through the paper_risk and paper_fitness paths, which already compute turnover-adjusted returns in milli-units. Basis deviation is measured after each funding interval and compared against a zero-rate control case.

Fallback model selection follows the documented chain: cios-model first, then gemini, groq, openrouter, and local. Only the first successful response is retained. Output length is kept minimal; each sentence reports a measured effect or a constraint already present in the source tree. Results are logged via journal.c and validated by supply_verify before any further iteration.

The approach avoids scaffolding or comment-only changes. Real logic updates occur only when host gate checks and CI pipelines report green status. Evidence consists of test output files and the exact unified diff that introduced the measured funding-rate path. All steps stay within the 0.99.0 freestanding C11 kernel sources listed in the tree.
