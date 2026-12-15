## Fitness weighting experiment for paper multi-timeframe strategies

This paper-only test evaluates fitness weighting across timeframes using cios-model fallback chain. No mainnet, keys, or live orders. Logic implements basic multi-timeframe aggregation with host gate checks. Tests verify weighting produces expected scores on synthetic data; failure occurs without the aggregation step. CI remains green on t3.micro guard. Evidence consists of test output showing pass after apply.
