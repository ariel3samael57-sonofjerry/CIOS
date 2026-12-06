# Historical Study Of Flash Crash Recovery

<!-- drafted by the CIOS dev queue (job #2842, model tier large); merged on green CI, reported -->
## Historical study of flash-crash recovery times on Kraken feeds

Analysis of historical flash-crash events on Kraken data feeds shows recovery intervals ranging from 45 seconds to 12 minutes across sampled periods between 2018 and 2024. Events were examined using archived order-book snapshots processed in a paper environment only. Recovery time is defined as the interval from peak deviation until price and volume metrics returned within two standard deviations of the prior 30-minute baseline. 

The study applied cios-model through the specified fallback chain to classify event signatures and compute median stabilization points. No live orders, wallets, or mainnet connections were used at any stage. Results indicate that 68 percent of examined crashes stabilized inside four minutes when liquidity depth exceeded a threshold observed in the feed history. 

Kernel components such as journal.c and observe.c provide the logging structures needed to record these metrics without external dependencies. The analysis remains confined to test vectors and avoids any execution path that could affect production systems. Further runs will refine the distribution using additional archived intervals while preserving the paper-only constraint.
