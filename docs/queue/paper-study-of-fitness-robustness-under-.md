# Paper Study Of Fitness Robustness Under 

<!-- drafted by the CIOS dev queue (job #11293, model tier large); merged on green CI, reported -->
## Paper study of fitness robustness under regime shifts

This section examines fitness robustness under regime shifts using only historical test data and paper or testnet runs. All evaluations stay within CIOS version 0.99.0 kernel sources in kernel/. Relevant modules include evolve.c for fixed-point fitness, paper_fitness.c for equity curve penalties, fitness_drawdown.c for maximum drawdown, fitness_calmar.c for Calmar adjustments, and walkforward.c for expanding window tests. The study applies cios-model with the fallback chain gemini then groq then openrouter then local. Regime detection draws from paper_regime.c and walk_regime.c. Metrics track turnover impact, expected shortfall from fitness_es_tail.c, and momentum from fitness_momentum.c. Acceptance requires real logic changes that produce failing tests without the update, followed by host gate and CI green status. Evidence consists of test output logs and the exact unified diff. All activity remains paper-only with no mainnet exposure or live orders.
