# Fitness Weighting Study For Latency Sens

<!-- drafted by the CIOS dev queue (job #3118, model tier large); merged on green CI, reported -->
## Fitness weighting study for latency-sensitive paper strategies

This research note examines multi-objective trade-offs when weighting fitness metrics for latency-sensitive paper strategies in CIOS version 0.99.0. The kernel maintains separate modules for paper backtesting, fitness calculation, risk correlation, and Monte Carlo robustness checks. Latency enters the evaluation through queue monitoring, event rings, and scheduler decisions that affect how quickly simulated orders can be processed on testnet data.

Primary objectives include maximizing risk-adjusted returns via Calmar weighting while constraining correlation limits and drawdown exposure. Secondary objectives penalize excessive latency by incorporating sequence numbers from eventfd and observation rings. Experiments logged in the scheduler show that test_vectors jobs achieve the highest historical success rate, suggesting that controlled, repeatable latency measurements improve overall fitness stability.

Trade-offs arise when increasing the weight on low-latency paths reduces the number of Monte Carlo runs feasible within t3.micro load limits. Conversely, heavier emphasis on robustness metrics can delay signal generation in observe and claim modules. Results indicate that a balanced weighting, favoring mid-tier remote model fallbacks over local inference, yields more consistent paper outcomes without violating additive-only drive rules or CI green-merge requirements. Further runs are needed to quantify exact latency thresholds for each strategy class.
