# Cross Asset Momentum Spillover Study For

<!-- drafted by the CIOS dev queue (job #14918, model tier large); merged on green CI, reported -->
## Cross-asset momentum spillover study for paper multi-pair evolve

This section documents a historical analysis of momentum spillover across asset pairs using the CIOS kernel evolve framework. All work remains limited to paper or testnet environments with no mainnet activity, real wallets, keys, or live orders permitted. The study employs cios-model under a strict fallback chain of gemini followed by groq, openrouter, and local execution to ensure reliable inference during regime detection and fitness scoring.

Kernel sources supply the required components. Files such as kernel/evolve.c, kernel/paper_fitness.c, kernel/walkforward.c, and kernel/fitness_momentum.c provide the base logic for fixed-point fitness, walk-forward expansion, and momentum oscillators. Changes target real implementation inside these modules so that tests fail without the update. Acceptance requires passing host gate checks and green CI runs with evidence consisting of test output plus the exact unified diff.

The analysis processes historical return series only. It applies regime filters from kernel/paper_regime.c and drawdown metrics from kernel/fitness_drawdown.c to quantify spillover effects. Output stays within the documented word limits and uses plain ASCII punctuation throughout.
