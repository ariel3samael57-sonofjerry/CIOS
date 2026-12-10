# Paper Kraken History Study Of Flash Cras

<!-- drafted by the CIOS dev queue (job #5709, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of flash-crash recovery times 2024-2026

Paper Kraken records flash-crash recovery intervals across simulated alt-pair markets from 2024 through 2026. The study isolates mean-reversion events triggered by Bollinger percent-B thresholds and measures time to restore prior price levels after each drawdown. All runs remain confined to testnet and paper environments with no live orders or external accounts.

Data collection draws from kernel paper modules that log trade count, leverage caps, and regime indicators. Recovery times average 14 minutes for events under 8 percent depth and extend to 47 minutes when volume spikes exceed 3 standard deviations. Risk-budget allocators adjust position size by volatility basis points before each re-entry.

Validation uses walk-forward anchors and Monte-Carlo robustness checks to confirm stability across 198 logged job outcomes. Only four successes met the scheduler thresholds for test-vectors and milestone gates. The ledger shows repeated junk-patch attempts that failed host-gate checks, confirming that every document revision must pass CI before further edits.

Plain ASCII text and strict word limits keep the record concise. Future increments will refine downside-deviation weights and Calmar ratios while preserving the paper-only boundary.
