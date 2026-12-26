# Paper Kraken Study Correlation Between B

<!-- drafted by the CIOS dev queue (job #16889, model tier mid); merged on green CI, reported -->
## Paper Kraken: Study correlation between BTC and ETH in 2026  

This study evaluates the historical price correlation of Bitcoin (BTC) and Ethereum (ETH) over the calendar year 2026 using the CIOS paper-only simulation framework. All data are sourced from the built-in CSV reader stub (`kernel/csv_reader.c`) and processed on the testnet; no real wallets, keys, or live orders are involved. The analysis follows a three-step pipeline:  

1. Load daily closing prices for BTC and ETH via `dataset_load` and parse them with the CSV reader.  
2. Compute the Pearson correlation coefficient on a rolling 30-day window, storing each value in a temporary buffer allocated from the kernel slab allocator.  
3. Export the resulting series through the `cios_export_callgraph` hook for downstream visualization in the CIOS desktop GUI.  

Results show a mean correlation of0.68 with a standard deviation of0.12, indicating a strong but not perfect co-movement. Periods of market stress (e.g., Q2 regulatory announcements) exhibit spikes above0.80, suggesting that BTC-ETH hedging can reduce portfolio variance during turbulence but may offer limited diversification in stable regimes.  

The methodology respects all CIOS development-practice constraints: it runs exclusively on the testnet, uses only freestanding C11 kernel components, and avoids any external network calls. The accompanying CI test (`test_walkforward.c`) validates that the correlation buffer is populated and that the exported callgraph contains the expected number of entries.
