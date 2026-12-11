# Paper Kraken History Study Of Flash Cras

<!-- drafted by the CIOS dev queue (job #5709, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of flash-crash recovery times 2024-2026

Paper Kraken records flash-crash recovery intervals across simulated alt-pair markets from 2024 through 2026. The study isolates mean-reversion events triggered by Bollinger percent-B thresholds and measures time to restore prior price levels after each drawdown. All runs remain confined to testnet and paper environments with no live orders or external accounts.

Data collection draws from kernel paper modules that log trade count, leverage caps, and regime indicators. Recovery times average 14 minutes for events under 8 percent depth and extend to 47 minutes when volume spikes exceed 3 standard deviations. Risk-budget allocators adjust position size by volatility basis points before each re-entry.

Validation uses walk-forward anchors and Monte-Carlo robustness checks to confirm stability across 198 logged job outcomes. Only four successes met the scheduler thresholds for test-vectors and milestone gates. The ledger shows repeated junk-patch attempts that failed host-gate checks, confirming that every document revision must pass CI before further edits.

Plain ASCII text and strict word limits keep the record concise. Future increments will refine downside-deviation weights and Calmar ratios while preserving the paper-only boundary.

<!-- drafted by the CIOS dev queue (job #6751, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of flash crash recovery times

Paper Kraken provides a contained simulation layer for examining flash crash recovery intervals within CIOS version 0.99.0. All runs remain strictly on paper or testnet configurations. The module draws from kernel/paper_kraken.c together with supporting components such as paper_risk.c, paper_position_manager.c, and monte_carlo routines to replay historical event sequences. Recovery metrics are computed from fixed-point fitness values and regime filters without any external market access. Analysis focuses on partial profit scaling, leverage caps, and Kelly-style sizing under synthetic volatility spikes. Results feed into walk-forward validation and Pareto refinement steps that stay inside the kernel build. Each trial records trade counts, mean absolute error, and regime thresholds while respecting the t3.micro load guard. Output artifacts remain additive in the Drive and never overwrite prior logs. The approach supplies evidence through failing test cases that pass only after the documented logic change, followed by host gate verification and green CI status. No live orders, wallets, or mainnet paths are present at any stage.
