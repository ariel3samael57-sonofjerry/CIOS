## Fitness Weighting Study for Paper Multi-Timeframe Strategies

This paper-only experiment examines fitness weighting across multiple timeframes for strategy evaluation. All work remains on testnet or simulated data with no live execution or real assets involved. Weighting factors combine short-term volatility measures with longer-term trend stability to produce a composite score. The approach avoids overfit by limiting parameters and enforcing cross-validation on historical segments only.

Implementation uses additive updates to existing drive files. Each candidate receives a normalized fitness value derived from return, drawdown, and consistency metrics. Multi-timeframe fusion applies linear coefficients tuned via grid search within bounded ranges. Results are logged as job outcomes under the test_vectors category to track success rates.

Validation requires the host gate and all tests to pass before any further change. The study records 198 total outcomes with emphasis on the four prior successes. Future iterations will refine coefficients only after confirming green CI status. No secrets, keys, or mainnet references appear in any artifact.
