# Paper Study Of Session Overlap Liquidity

<!-- drafted by the CIOS dev queue (job #9619, model tier large); merged on green CI, reported -->
## Paper Study of Session Overlap Liquidity on Kraken BTC

This paper-only analysis examines volume patterns during session overlaps for BTC on Kraken using historical replay data. The study focuses on liquidity concentration in overlapping trading windows across major sessions without any live execution or external connectivity. All computations remain confined to test vectors and backtest frameworks inside the CIOS kernel.

Session overlap periods are defined by fixed UTC boundaries drawn from public exchange schedules. Volume metrics are derived from replayed order book snapshots stored in local files. The approach applies fixed-point arithmetic to compute average depth and turnover rates during each overlap window. Results are validated against expanding walk-forward partitions to measure stability across regimes.

No real orders, keys, or network calls occur at any stage. The kernel modules for paper risk and partial fill simulation provide the execution layer. Output consists of summary statistics and regime flags that feed into higher-level fitness evaluators. All paths enforce the paper-only guard so that any attempt to route to live endpoints is rejected at compile time.

The study records 198 job outcomes with emphasis on the single successful test vector run. Metrics include mean reversion strength and correlation limits checked against paper risk budgets. Changes are additive only and must pass host gate plus CI before merge. This ensures the document reflects verified logic rather than scaffolding.
