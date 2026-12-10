# Paper Only Indicator Parameter Sensitivi

<!-- drafted by the CIOS dev queue (job #5549, model tier large); merged on green CI, reported -->
## Paper-only: Indicator parameter sensitivity report

This section documents parameter sensitivity analysis for indicators used in paper backtesting and fitness evaluation within CIOS. All work remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, or live orders permitted. Sources such as paper_backtest.c, paper_fitness.c, paper_risk.c, and paper_evolve_fitness.c supply the core routines for mean-reversion, downside deviation, Kelly variants, and multi-objective weights.

Analysis proceeds by varying inputs including Bollinger periods, ADX thresholds, ATR percentages, and risk budget factors across multiple runs. Results feed into monte_carlo_robustness checks and walkforward validation to measure stability. Output consists of plain text tables and summary statistics that record changes in profit factor, maximum drawdown, and Calmar ratio. The process uses the cios-model with the specified fallback chain to generate reports only after host gate verification and test passage. Updates stay additive and respect load limits on the target platform.
