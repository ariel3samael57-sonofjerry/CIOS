# Document Gap Report For Missing Simulati

<!-- drafted by the CIOS dev queue (job #11790, model tier large); merged on green CI, reported -->
## Document gap report for missing simulation primitives in Skynet

Current kernel sources contain multiple paper-only modules for backtesting and fitness evaluation. Files such as paper_backtest.c, paper_drawdown.c, paper_evolve_fitness.c, paper_fitness.c, paper_mae.c, paper_risk.c, cios_monte_carlo.c, and fitness_drawdown.c supply basic equity curves, drawdown checks, and regime filters. These operate under testnet constraints with no live execution paths.

Gaps remain in unified simulation primitives required for Skynet closure. No single entry point combines walk-forward stability, expected shortfall tails, and diversity penalties across the evolve and learn modules. Monte Carlo robustness checks exist in isolation but lack hooks to journaled memory or syscall timestamps. Regime detection via ADX or momentum oscillators appears in separate stubs without cross-validation against Hurst or Ichimoku paper logic.

Missing elements include portable frame-level simulation anchors and sequence-numbered event rings for multi-subscriber fitness runs. These omissions prevent full host-gate verification and CI passage on simulation workloads. Evidence from logged job outcomes shows zero successes in related doc and code categories, confirming the need for targeted additions that pass failing tests only after real logic integration.

<!-- drafted by the CIOS dev queue (job #14865, model tier large); merged on green CI, reported -->
## Document gap report for missing simulation primitives in AI lang

Research note from engineering app records absence of core simulation primitives for AI lang contracts inside the kernel tree. Existing paper fitness, walkforward, monte carlo and regime modules cover basic backtesting yet lack dedicated AI lang entry points for regime aware position sizing, tail risk gating and diversity adjusted fitness. No files expose cios-model integration with the required fallback chain of gemini then groq then openrouter then local. All work remains restricted to paper or testnet execution with no mainnet paths or live keys present. Acceptance requires real logic additions that produce failing tests until merged, followed by host gate and CI green status. Evidence must include captured test output plus the exact diff that supplies the missing functions. Current coverage shows 198 logged outcomes with only four successes across smart contract and related kinds, confirming the simulation gap blocks further progress on AI lang milestones.
