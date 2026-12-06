# Paper Kraken Fitness Weighting Study For

<!-- drafted by the CIOS dev queue (job #2892, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for Calmar vs Omega ratio balance

This paper-only multi-objective analysis examines fitness weighting between Calmar ratio and Omega ratio within CIOS kernel evaluation pipelines. The study uses cios-model with fallback chain gemini then groq then openrouter then local to generate parameter sets for paper backtests. All runs remain confined to test vectors and simulated market data. No live orders or external accounts participate.

The analysis isolates weighting coefficients that maximize combined robustness scores across multiple strategy classes. Calmar ratio emphasizes drawdown control while Omega ratio captures upside asymmetry. Balanced weights are derived from repeated Monte Carlo trials on historical alt-pair series. Results feed into evolve and paper_fitness modules for scheduler scoring.

Output metrics include correlation limits, return-to-risk profiles, and batch stability indicators. The process records 198 prior job outcomes to refine selection criteria. Only additive documentation updates occur. All steps follow established CIOS practices for minimal, verifiable changes.
