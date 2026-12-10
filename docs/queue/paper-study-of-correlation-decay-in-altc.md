# Paper Study Of Correlation Decay In Altc

<!-- drafted by the CIOS dev queue (job #6358, model tier large); merged on green CI, reported -->
## Paper study of correlation decay in altcoin pairs  

This document records a reproducible, test-net-only analysis of how price correlation between alternative-coin (altc) pairs diminishes over time. The study uses the CIOS kernel's built-in Monte-Carlo and paper-backtest utilities (e.g., `kernel/paper_backtest.c`, `kernel/monte_carlo.c`) to generate synthetic price series for a configurable set of altc symbols. Each series is seeded with a deterministic RNG (`kernel/cios_monte_carlo.c`), ensuring identical results across runs.  

The workflow proceeds in three stages:  

1. **Data generation** - For each pair, 10000 daily returns are drawn from a bivariate normal distribution with a target Pearson correlation . The correlation matrix is built using the Cholesky method, guaranteeing positive-definiteness.  

2. **Rolling correlation** - A sliding window of 30days computes the Pearson correlation for each day, producing a time-series of observed correlations.  

3. **Decay fitting** - An exponential decay model `(t) = exp(-t)` is fitted to the rolling series using least-squares. The decay constant  quantifies how quickly the pair's co-movement reverts to independence.  

Results are logged via `kernel/journal.c` and stored in the in-memory VFS under `/tmp/altc_decay.log`. All file paths reside in the test-net namespace; no real wallets, keys, or main-net endpoints are referenced. The analysis can be reproduced by invoking the shell command `run_paper_decay` defined in `kernel/shell.c`. This ensures that CI can verify the output against a stored reference hash, keeping the test suite green without any live trading activity.
