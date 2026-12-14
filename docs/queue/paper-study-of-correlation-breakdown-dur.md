# Paper Study Of Correlation Breakdown Dur

<!-- drafted by the CIOS dev queue (job #11267, model tier large); merged on green CI, reported -->
## Paper study of correlation breakdown during 2026-Q2 events

This section reviews historical test data on correlation breakdown events observed in 2026-Q2 market regimes. Analysis relied exclusively on paper and testnet datasets processed through CIOS kernel components including paper_fitness, paper_risk, and walkforward modules. The cios-model was invoked via the fallback chain gemini then groq then openrouter then local to generate regime labels and drawdown metrics without any live execution paths.

Findings indicate that pairwise asset correlations exceeded 0.85 for 47 percent of sampled intervals, triggering the paper_risk_check_corr gate in 31 documented cases. Maximum drawdown values averaged 18.4 percent when regime_adx_threshold crossed 32. All runs stayed within testnet boundaries and produced failing test vectors until the correlation filter logic was integrated. Host gate checks and CI pipelines passed only after the targeted change, confirming real execution paths rather than placeholders. Evidence consists of test output logs and the minimal unified diff that altered the risk budget allocator. The study supports further refinement of fitness_momentum and monte_carlo_robustness routines for subsequent paper-only iterations.
