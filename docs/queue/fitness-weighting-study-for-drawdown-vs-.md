# Fitness Weighting Study For Drawdown Vs 

<!-- drafted by the CIOS dev queue (job #3138, model tier mid); merged on green CI, reported -->
## Fitness weighting study for drawdown vs return in paper evolve

This paper-only multi-objective analysis examines trade-offs between drawdown control and return generation inside the evolve fitness pipeline. The study isolates weighting parameters that balance Calmar-style ratios against raw performance metrics while remaining confined to simulated environments. All runs use test vectors and historical replay data with no external connectivity or live execution paths.

The approach applies sequential model routing through cios-model followed by the specified fallback chain to ensure consistent evaluation across repeated trials. Emphasis is placed on additive documentation updates that record observed correlations without altering core kernel sources. Results track how incremental weight adjustments affect robustness scores and maximum adverse excursion under controlled Monte Carlo conditions.

Findings indicate that moderate emphasis on drawdown penalties improves stability metrics while preserving acceptable return profiles in the paper setting. Further iterations will refine the parameter space using only the established scheduler priorities and documented job outcome logs. All activity adheres to additive file practices and avoids any production or mainnet exposure.
