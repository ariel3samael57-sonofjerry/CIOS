# Paper Kraken Fitness Weighting Study For

<!-- drafted by the CIOS dev queue (job #2892, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for Calmar vs Omega ratio balance

This paper-only multi-objective analysis examines fitness weighting between Calmar ratio and Omega ratio within CIOS kernel evaluation pipelines. The study uses cios-model with fallback chain gemini then groq then openrouter then local to generate parameter sets for paper backtests. All runs remain confined to test vectors and simulated market data. No live orders or external accounts participate.

The analysis isolates weighting coefficients that maximize combined robustness scores across multiple strategy classes. Calmar ratio emphasizes drawdown control while Omega ratio captures upside asymmetry. Balanced weights are derived from repeated Monte Carlo trials on historical alt-pair series. Results feed into evolve and paper_fitness modules for scheduler scoring.

Output metrics include correlation limits, return-to-risk profiles, and batch stability indicators. The process records 198 prior job outcomes to refine selection criteria. Only additive documentation updates occur. All steps follow established CIOS practices for minimal, verifiable changes.

<!-- drafted by the CIOS dev queue (job #4334, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for profit factor vs max DD

This section records paper-only parameter tuning research on fitness weighting between profit factor and maximum drawdown. The work uses kernel sources at version 0.99.0 and stays inside testnet and simulated environments. Kernel/paper_kraken.c supplies the pareto entry point. Kernel/paper_fitness.c defines the core fitness structures. Kernel/paper_backtest.c implements mean-reversion backtests on alt pairs. Kernel/paper_risk.c and kernel/fitness_calmar.c provide risk budget and Calmar weighting helpers. Kernel/monte_carlo.c and kernel/strategy_robustness.c support robustness checks across multiple runs. Kernel/paper_regime.c adds regime threshold logic. All changes follow additive drive rules and remain local until CI passes. The study records outcomes through the job queue and scheduler metrics. No mainnet activity, real wallets, or live orders occur at any stage. Parameter sets are evaluated only on historical or generated paper data. Results feed later queue jobs for refinement.
