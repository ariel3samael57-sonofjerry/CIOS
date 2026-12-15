# Write Gap Report For Missing Dimensional

<!-- drafted by the CIOS dev queue (job #12896, model tier large); merged on green CI, reported -->
## Write gap report for missing dimensional units in SEAL

Current SEAL engineering research lacks native dimensional units in fitness, risk, and paper modules. Numeric operations in fitness.c, paper_fitness.c, evolve.c, and risk_paper.c treat values without explicit tracking for basis points, percent returns, or volatility scales. This produces silent mismatches during regime checks in paper_regime.c and drawdown calculations in paper_drawdown.c. Monte carlo runs in cios_monte_carlo.c and walkforward logic in walkforward.c inherit the same gap, reducing reliability of combined metrics. The cios-model fallback chain gemini then groq then openrouter then local supports targeted research into unit-aware extensions. All activity stays paper or testnet only. Acceptance requires real logic changes that cause tests to fail without the update and pass after it, plus host gate and CI green. Evidence consists of test output and the exact diff.
