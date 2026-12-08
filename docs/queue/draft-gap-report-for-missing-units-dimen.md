# Draft Gap Report For Missing Units Dimen

<!-- drafted by the CIOS dev queue (job #4579, model tier large); merged on green CI, reported -->
## Draft gap report for missing units/dimensional analysis in Skynet engineering research

Skynet numeric modules show repeated gaps in unit tracking and dimensional consistency. Files such as monte_carlo.c, fitness_calmar.c, paper_fitness.c, paper_risk.c, and synth_mean_reversion.c perform floating-point calculations on returns, drawdowns, and regime scores yet store values without declared units or conversion checks. Similar patterns appear in pareto_refine.c, walk_regime.c, and risk_budget.c where weights and thresholds are manipulated without explicit scaling or base-unit annotations.

The absence creates silent mismatches when outputs feed into claim.c, evolve.c, or queue_monitor.c. No source file implements a lightweight dimension tag or compile-time check suitable for freestanding C11. Kernel numerics therefore rely on implicit assumptions that vary across paper backtests and test vectors.

A minimal plan calls for a single new header that defines unit enums and a small validation routine. The routine would be added only after local test runs confirm no size increase beyond t3.micro limits. Changes stay confined to numeric paths, use the cios-model chain with gemini then groq then openrouter then local fallback, and remain paper-only. This closes the most frequent source of numeric drift while preserving existing file counts and avoiding any live execution.
