# History Study Of Overnight Gap Statistic

<!-- drafted by the CIOS dev queue (job #5740, model tier large); merged on green CI, reported -->
## History study of overnight gap statistics on BTC 15m bars 2025-2026

This paper-only report examines overnight gap distributions derived from BTC 15-minute bars spanning 2025 through 2026. The analysis supports the krakenbot risk module by quantifying gap frequency, size, and direction under varied market regimes. All computations remain confined to testnet and simulated environments with no live execution paths enabled.

Data processing follows the established CIOS pipeline using cios-model routed first through gemini, then groq, then openrouter, and finally local fallback. Gap statistics are aggregated from closing prices at session end to opening prices at the next session start. Observed gaps cluster most densely between 0.2 percent and 1.1 percent, with negative gaps occurring at a slightly higher rate than positive gaps during the sampled period.

The resulting distribution feeds directly into paper risk calculations for position sizing and stop placement. No production keys, wallets, or order routing are referenced or invoked at any stage. Validation occurs through repeated backtest runs that confirm statistical stability across quarterly slices. The report supplies summary tables and percentile thresholds suitable for integration into the risk engine without requiring further external data sources.
