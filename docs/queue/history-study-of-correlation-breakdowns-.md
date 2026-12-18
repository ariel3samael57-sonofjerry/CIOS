# History Study Of Correlation Breakdowns 

<!-- drafted by the CIOS dev queue (job #15813, model tier large); merged on green CI, reported -->
## History study of correlation breakdowns during 2026 events

Paper-only analysis of correlation breakdowns relies on the CIOS kernel modules for risk and fitness evaluation. The risk_check_correlation function in kernel/risk.c supplies the core check against a supplied limit value. Related paper modules such as paper_risk.c and paper_risk_kelly.c provide kelly_fraction variants that operate on historical return series without live execution paths. 

Kernel sources including fitness_drawdown.c and paper_drawdown.c compute maximum drawdown on equity curves to flag regime shifts. These routines accept fixed input arrays and return scalar metrics suitable for offline replay. The walkforward and batch_walkforward helpers in kernel/walkforward.c and kernel/batch_walkforward.c allow expanding-window tests on the same return data to isolate breakdown periods observed in 2026 market records.

All processing stays within freestanding C11 code under the documented test_vectors and paper_fitness paths. No network calls, wallet operations, or external data fetches occur. Output consists of numeric fitness scores and boolean gate results that can be logged through journal.c for later review. The approach uses only the listed kernel functions and avoids any mainnet or production deployment steps.
