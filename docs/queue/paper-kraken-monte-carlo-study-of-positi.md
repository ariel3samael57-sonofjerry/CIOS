# Paper Kraken Monte Carlo Study Of Positi

<!-- drafted by the CIOS dev queue (job #4342, model tier large); merged on green CI, reported -->
## Paper Kraken: Monte Carlo study of position sizing under slippage

This paper-only risk research examines position sizing rules under simulated slippage using Monte Carlo methods. The study draws on kernel components such as paper_kraken.c for Pareto analysis, monte_carlo.c for robustness runs, paper_risk.c for Kelly variants, and strategy_robustness.c for repeated trials. All work stays within testnet bounds and avoids any live execution paths.

The approach runs multiple forward passes on historical alt-pair data to measure drawdown impact when slippage widens. Each trial records entry size, exit fill, and net return after costs. Results feed a simple allocator that caps exposure per regime. Changes remain small and local, with commits kept testable on the current kernel tree.

Fallback model selection follows the defined chain to ensure consistent output. No mainnet activity, wallet access, or production keys appear at any stage. The document records only simulated metrics and configuration notes suitable for later review after the stated date threshold.
