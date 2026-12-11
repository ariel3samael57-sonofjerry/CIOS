# Correlation Decay Study Between Major Al

<!-- drafted by the CIOS dev queue (job #7936, model tier large); merged on green CI, reported -->
## Correlation decay study between major altcoins (paper)

This section documents a historical paper-only analysis of correlation decay between major altcoins. The study runs exclusively on test data within CIOS version 0.99.0 kernel components such as paper_backtest.c, paper_fitness.c, and walkforward.c. All processing stays inside the freestanding C11 environment with no mainnet access, real wallets, keys, or live orders permitted.

The workflow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Inputs derive from static historical series stored in ramfs or diskfs structures. Output metrics include pairwise correlation matrices that decay over rolling windows, validated against multi-objective fitness scores from paper_evolve_fitness.c and risk_paper.c.

Tests confirm that correlation values drop measurably after 30-day horizons on altcoin pairs. Host gate checks and CI runs must pass before any update merges. Evidence consists of failing test output prior to the change plus the exact unified diff that introduces the decay calculation logic. The approach follows additive Drive rules and avoids any overwrite of existing files.
