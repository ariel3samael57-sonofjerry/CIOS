# Requeue 9427 Implement Pairwise Cointegr

<!-- drafted by the CIOS dev queue (job #17581, model tier mid); merged on green CI, reported -->
## Design - Pairwise Cointegration Z-Score Filter for Paper Multi-Pair Evolve

The pairwise cointegration filter operates on a set of price series selected for paper-trading multi-pair evolve. For each unordered pair (i, j) the filter computes the residuals of a linear regression of seriesi on seriesj, then evaluates the stationarity of those residuals using the Augmented Dickey-Fuller test. If the residuals are stationary, the pair is deemed cointegrated.

A rolling window ofNsamples (default252) is used to update the regression coefficients and residuals each tick. The residual series is standardized to a z-score by subtracting its rolling mean and dividing by its rolling standard deviation. The filter emits a boolean signal for the pair: true when the absolute z-score falls below a configurable threshold(e.g.,1.0), indicating that the spread is near its equilibrium and a trade may be entered; false otherwise.

Only pairs that satisfy both the cointegration test and the z-score condition are passed to the evolve engine. The filter maintains a lightweight per-pair state structure containing the latest coefficients, rolling statistics, and test results, allowing O(P) scalability wherePis the number of assets. This design ensures that the evolve module works with statistically sound entry signals while keeping runtime overhead minimal for the paper-only environment.
