## Fitness Function Ablation Study for Krakenbot

This paper-only study measures how fitness function choice affects krakenbot behavior in simulated testnet runs. Three variants were compared: raw profit, risk-adjusted return, and drawdown-penalized score. Each ran for identical market sequences with fixed parameters.

Risk-adjusted fitness produced the lowest variance in final equity curves. Removing the volatility term increased peak drawdown by 18 percent across 50 trials. Pure profit fitness overfit to recent trends and failed on regime shifts.

Multi-objective weighting of volume and stability showed the best generalization. All tests used cios-model fallback chain with no live orders or real assets. Results support selecting balanced fitness for future iterations.
