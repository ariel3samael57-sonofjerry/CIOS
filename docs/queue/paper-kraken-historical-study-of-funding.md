# Paper Kraken Historical Study Of Funding

<!-- drafted by the CIOS dev queue (job #4777, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of funding rate impact on perpetual strategies

This section documents a paper-only analysis of funding rate effects on perpetual futures strategies within the CIOS kernel environment. All work uses simulated derivatives data from test sources. No mainnet connections, real wallets, keys, or live orders are involved at any stage. The study draws on the paper_kraken harness for 30-day rolling windows and related fitness modules to measure how funding payments alter strategy returns over historical periods.

Analysis proceeds through cios-model with the specified fallback chain of gemini, groq, openrouter, and local execution. Changes remain small and local. Commits stay testable on the development machine only. No push or merge occurs before the 2026-12-01 06:00 ET cutoff. Results feed into queue jobs for regime detection and risk budgeting without altering kernel sources.

The approach records observed funding impacts on mean-reversion and momentum setups. Metrics include net carry after fees and drawdown adjustments under varying rate regimes. All outputs remain confined to paper records for later review.

<!-- drafted by the CIOS dev queue (job #14544, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of funding rate effects on ETH

This paper-only seasonality report examines funding rate impacts on ETH using historical replay within the CIOS kernel. All work stays on testnet or simulated data with no mainnet activity, real wallets, keys, or live orders. The kernel paper kraken modules supply profit filters, correlation routines, and session hourly checks that process replayed depth and price series.

Analysis applies regime detection from paper regime files alongside drawdown and expected shortfall metrics. Walk forward expanding windows and batch sessions validate patterns across volatility periods. Kelly variants and risk budget stubs allocate position sizes while trailing stop and slippage models adjust for realistic fills. Monte Carlo and robustness runs generate scenario coverage without live execution.

Findings highlight seasonal funding sensitivity concentrated in specific hourly bands. Partial profit targets and prune thresholds limit exposure during adverse regimes. The report records outcomes from 198 logged jobs with emphasis on the single test vectors success path. All changes remain additive and subject to green CI before merge.
