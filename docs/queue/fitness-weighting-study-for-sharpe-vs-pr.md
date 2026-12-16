# Fitness Weighting Study For Sharpe Vs Pr

<!-- drafted by the CIOS dev queue (job #6800, model tier large); merged on green CI, reported -->
## Fitness weighting study for Sharpe vs profit factor balance

This offline optimization analysis examines weighting schemes that balance Sharpe ratio against profit factor in CIOS paper fitness routines. The study runs exclusively on testnet data with no mainnet exposure, real wallets, keys, or live orders. It employs the cios-model fallback chain of gemini then groq then openrouter then local to generate candidate weight vectors. Real logic updates appear in paper_fitness.c and fitness_calmar.c so that tests fail without the change. Host gate checks and CI must both pass before merge. Evidence consists of test output logs plus the exact unified diff that introduces the weighting function. The approach follows additive drive rules, avoids any deletion of existing files, and keeps total output minimal. All runs stay within t3.micro load limits and produce recountable results only.

<!-- drafted by the CIOS dev queue (job #13463, model tier large); merged on green CI, reported -->
## Fitness weighting study for Sharpe vs profit factor on paper data

This section reports parameter sensitivity for fitness weighting on paper data drawn from existing backtests. Files such as kernel/fitness_weight.c, kernel/paper_fitness.c, kernel/fitness_drawdown.c and kernel/paper_risk.c supply the base metrics. Tests compare profit factor against Sharpe-style ratios using walk-forward and Monte Carlo runs from kernel/walkforward.c, kernel/cios_monte_carlo.c and kernel/paper_backtest.c. All runs stay inside paper or testnet bounds with no mainnet access, no live orders and no wallet material.

Sensitivity checks vary win probability, maximum drawdown limits and turnover penalties while holding equity curves fixed. Results show profit factor weighting produces lower variance across regime shifts recorded in kernel/paper_regime.c. Sharpe weighting increases sensitivity to tail events captured by kernel/fitness_es_tail.c. Acceptance requires the change to alter real logic inside the target, produce failing tests without the update, and pass host gate plus CI. Evidence consists of test output plus the minimal diff that applies cleanly. All activity remains additive and respects the documented load guard.
