# Draft Numerics Rigor Spec For Cios Langu

<!-- drafted by the CIOS dev queue (job #7257, model tier large); merged on green CI, reported -->
## Draft numerics rigor spec for CIOS languages

The CIOS kernel version 0.99.0 defines numeric rigor for paper-only modules that compute fitness, evolution, and Monte Carlo paths. All arithmetic stays in fixed-point milli-units inside evolve.c, paper_fitness.c, fitness_calmar.c, and cios_monte_carlo.c. Every result carries explicit bounds, overflow guards, and deterministic seeding from the constant 0x123456789abcdef0ULL. Multi-objective scoring combines profit factor, maximum drawdown, and turnover with documented weights; no floating-point host variance is tolerated. Acceptance requires real logic inserted into the target file, a test that fails before the edit, and both host gate and CI green after the change. Evidence consists of captured test output plus the minimal unified diff. Model generation follows the ordered fallback chain of cios-model, gemini, groq, openrouter, then local only when prior steps are unavailable. All artifacts remain confined to testnet or paper contexts with no external network actions.
