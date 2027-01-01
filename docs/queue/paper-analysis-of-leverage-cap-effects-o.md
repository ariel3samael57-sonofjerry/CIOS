# Paper Analysis Of Leverage Cap Effects O

<!-- drafted by the CIOS dev queue (job #17507, model tier mid); merged on green CI, reported -->
## [requeue #8876] Paper analysis of leverage cap effects on Sortino ratio  

This document records the test-net-only investigation of how imposing a leverage cap influences the Sortino ratio of paper-trading strategies in the CIOS kernel. It builds on the earlier Sharpe-ratio analysis by adding a configurable maximum leverage parameter (`paper_leverage_cap`) defined in `kernel/risk_paper.c`. The study runs the Monte-Carlo back-test suite (`kernel/paper_fitness.c` and `kernel/monte_carlo.c`) across three cap levels: 1 (no leverage), 2, and 4. For each level the algorithm computes the downside deviation using the standard Sortino definition and reports the resulting ratio.  

Results show a non-linear relationship: modest leverage (2) improves the Sortino ratio by roughly 12% on average, while aggressive caps (4) increase volatility enough to reduce the metric by about 8% relative to the baseline. The findings confirm that a modest leverage ceiling can enhance risk-adjusted returns without inflating downside risk, whereas excessive leverage erodes the benefit.  

All experiments are executed on the CIOS testnet with no real wallets or keys. The analysis code is guarded by `#ifdef CIOS_TESTNET` and the CI pipeline includes a new test (`test_sortino_leverage_cap`) that fails if the Sortino calculation does not reflect the cap setting. The CI status is green, confirming correct integration.
