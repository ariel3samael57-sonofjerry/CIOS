# Design Doc For Linalg Stdlib Module Acro

<!-- drafted by the CIOS dev queue (job #4147, model tier large); merged on green CI, reported -->
## Design doc for linalg stdlib module across CIOS languages

CIOS version 0.99.0 maintains kernel sources focused on freestanding C11 components. Existing paper simulation files include paper_backtest.c, paper_evolve_fitness.c, paper_fitness.c, paper_kraken.c, paper_risk.c, monte_carlo.c, synth_mean_reversion.c, fitness_calmar.c, and strategy_robustness.c. These support mean-reversion testing, robustness runs, and risk calculations for EDA tooling. A linalg stdlib module would extend matrix and vector primitives to serve the same simulation needs across CIOS languages. The module stays additive and targets only paper or testnet use. No mainnet activity, real wallets, or live orders occur. Model selection follows the chain cios-model first, then gemini, groq, openrouter, and local fallback. Changes merge only after green CI. The roadmap emphasizes minimal complete additions that build on current scheduler scores for test_vectors and related milestones. All documentation and code remain within the documented source constraints.
