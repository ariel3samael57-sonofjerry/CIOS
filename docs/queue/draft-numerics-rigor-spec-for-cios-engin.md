# Draft Numerics Rigor Spec For Cios Engin

<!-- drafted by the CIOS dev queue (job #2997, model tier large); merged on green CI, reported -->
## Draft numerics rigor spec for CIOS engineering apps (ENGRES)

This section defines the ENGRES capability for a STEM research kit in CIOS version 0.99.0. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. The kit supports numerical methods through kernel components such as paper_backtest.c, paper_evolve_fitness.c, paper_fitness.c, paper_risk.c, monte_carlo.c, and fitness_calmar.c. Model selection follows the chain cios-model, then gemini, then groq, then openrouter, then local fallback. Computations require exact validation against existing functions for correlation limits, Calmar weighting, and robustness runs. Outputs stay minimal and additive. Documents record only verified results from these sources. Changes apply only when prior checks pass. This approach ensures traceable numerics without excess tokens or repeated calls.

<!-- drafted by the CIOS dev queue (job #4131, model tier large); merged on green CI, reported -->
## Draft numerics rigor spec for CIOS engineering applications (ENGRES)

This section defines requirements for numerical precision and validation in CIOS engineering applications. All work remains restricted to paper or testnet settings with no connection to live systems. Computations must employ deterministic algorithms that produce identical results across repeated runs on supported architectures. Model queries follow the ordered fallback sequence of cios-model, gemini, groq, openrouter, and local execution when prior options are unavailable. 

Engineering modules incorporate fixed-point arithmetic where possible to eliminate floating-point variance. Monte Carlo and backtest routines require explicit seed control and result cross-checks against reference vectors. Risk and fitness calculations include bounds checks and error accumulation tracking. Documentation updates record exact method versions and test outcomes. Changes to numerical code undergo review for minimal impact on existing kernel paths. Validation occurs through isolated test vectors before any integration step. This approach maintains consistency while supporting continued refinement of engineering features within CIOS.
