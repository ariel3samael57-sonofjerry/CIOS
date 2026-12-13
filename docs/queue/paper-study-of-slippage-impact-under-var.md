# Paper Study Of Slippage Impact Under Var

<!-- drafted by the CIOS dev queue (job #6124, model tier large); merged on green CI, reported -->
## Paper study of slippage impact under varying order sizes

Simulation-based analysis on public tick data examines how order size affects execution slippage within CIOS paper environments. The study relies on components such as paper_backtest, paper_fitness, monte_carlo, and evolve to run controlled scenarios without live markets. Public tick data feeds into fixed-point fitness calculations that track turnover and expected shortfall under increasing position sizes. Results show slippage rising nonlinearly beyond certain thresholds, with regime detection via walkforward and pareto refinement used to isolate stable parameter sets. All runs stay on testnet or paper configurations using cios-model with the specified fallback chain. Evidence consists of test output confirming logic changes and unified diffs that apply cleanly under CI gates. The approach avoids any mainnet activity, real wallets, or secret material while producing measurable impact curves for risk budgeting.
