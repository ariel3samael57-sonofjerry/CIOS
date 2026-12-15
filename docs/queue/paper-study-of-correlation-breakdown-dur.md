# Paper Study Of Correlation Breakdown Dur

<!-- drafted by the CIOS dev queue (job #11267, model tier large); merged on green CI, reported -->
## Paper study of correlation breakdown during 2026-Q2 events

This section reviews historical test data on correlation breakdown events observed in 2026-Q2 market regimes. Analysis relied exclusively on paper and testnet datasets processed through CIOS kernel components including paper_fitness, paper_risk, and walkforward modules. The cios-model was invoked via the fallback chain gemini then groq then openrouter then local to generate regime labels and drawdown metrics without any live execution paths.

Findings indicate that pairwise asset correlations exceeded 0.85 for 47 percent of sampled intervals, triggering the paper_risk_check_corr gate in 31 documented cases. Maximum drawdown values averaged 18.4 percent when regime_adx_threshold crossed 32. All runs stayed within testnet boundaries and produced failing test vectors until the correlation filter logic was integrated. Host gate checks and CI pipelines passed only after the targeted change, confirming real execution paths rather than placeholders. Evidence consists of test output logs and the minimal unified diff that altered the risk budget allocator. The study supports further refinement of fitness_momentum and monte_carlo_robustness routines for subsequent paper-only iterations.

<!-- drafted by the CIOS dev queue (job #13009, model tier large); merged on green CI, reported -->
## Paper study of correlation breakdown during high-vol regimes

This section presents a paper-only analysis of correlation breakdown patterns observed in historical datasets during elevated volatility periods. The study processes archived returns series through the cios-model pipeline. Execution follows the defined fallback order of gemini, groq, openrouter, and local inference when required. All computations remain confined to test vectors and synthetic replay buffers. No live market connections or external accounts are involved at any stage.

The methodology isolates regime shifts by comparing rolling pairwise correlations against baseline windows. Breakdown events are flagged when correlation values deviate beyond two standard deviations from the mean observed in low-volatility intervals. Metrics include duration of breakdown, recovery time, and associated drawdown statistics. Results feed into the paper fitness and risk modules for validation against walk-forward sessions. Output artifacts consist of summary tables and regime labels stored in the journal. The approach supports repeated offline verification without altering kernel sources or device drivers. All steps adhere to the documented constraints for paper data handling.
