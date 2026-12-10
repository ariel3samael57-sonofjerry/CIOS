# Historical Study Of Overnight Gap Statis

<!-- drafted by the CIOS dev queue (job #5501, model tier large); merged on green CI, reported -->
## Historical study of overnight gap statistics on 20 Kraken pairs

This paper-only study examines overnight gap statistics across twenty Kraken trading pairs using historical price data. The analysis focuses on gap size, frequency, and direction without any live execution or real capital exposure. All computations run inside the CIOS kernel environment through paper backtest modules and fitness evaluation routines.

Data selection covers major pairs with sufficient history to support regime detection and walk-forward checks. Overnight gaps are measured from prior close to next open, then aggregated by pair and market condition. Summary statistics include mean gap, standard deviation, maximum adverse move, and occurrence rate per weekday.

Results feed into risk budget allocation and mean-reversion signal filters already present in the kernel. No mainnet orders, wallet keys, or external accounts are involved at any stage. The study follows the established scheduler path that requires host gate approval and test passage before any further integration. Output remains limited to internal logs and documented metrics for later review.
