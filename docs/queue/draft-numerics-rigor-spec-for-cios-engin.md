# Draft Numerics Rigor Spec For Cios Engin

<!-- drafted by the CIOS dev queue (job #2997, model tier large); merged on green CI, reported -->
## Draft numerics rigor spec for CIOS engineering apps (ENGRES)

This section defines the ENGRES capability for a STEM research kit in CIOS version 0.99.0. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. The kit supports numerical methods through kernel components such as paper_backtest.c, paper_evolve_fitness.c, paper_fitness.c, paper_risk.c, monte_carlo.c, and fitness_calmar.c. Model selection follows the chain cios-model, then gemini, then groq, then openrouter, then local fallback. Computations require exact validation against existing functions for correlation limits, Calmar weighting, and robustness runs. Outputs stay minimal and additive. Documents record only verified results from these sources. Changes apply only when prior checks pass. This approach ensures traceable numerics without excess tokens or repeated calls.
