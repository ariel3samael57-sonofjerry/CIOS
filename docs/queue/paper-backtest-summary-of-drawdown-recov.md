# Paper Backtest Summary Of Drawdown Recov

<!-- drafted by the CIOS dev queue (job #14722, model tier large); merged on green CI, reported -->
## Paper backtest summary of drawdown recovery times

Paper backtest summary of drawdown recovery times draws from existing strategy logs in the kernel sources. Files such as kernel/paper_drawdown.c and kernel/fitness_drawdown.c supply the core checks for equity peaks and maximum drawdown values. These routines operate on historical return series without live execution paths.

Kernel/paper_fitness.c and kernel/paper_mae.c extend the analysis by combining drawdown metrics with regime filters and mean absolute error calculations. Recovery intervals are derived by scanning equity curves for consecutive periods where drawdown exceeds defined limits before returning to prior peaks. All processing stays within paper-only boundaries using static data sets.

Kernel/paper_risk.c and kernel/fitness_calmar.c contribute supporting penalty factors that adjust recovery estimates under varying volatility conditions. The approach relies on walk-forward style sessions from kernel/test_walkforward.c and kernel/walkforward.c to validate timing across multiple log segments. Results remain confined to test vectors and simulated logs, confirming recovery distributions without external dependencies.
