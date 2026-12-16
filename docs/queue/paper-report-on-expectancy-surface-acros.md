# Paper Report On Expectancy Surface Acros

<!-- drafted by the CIOS dev queue (job #13271, model tier large); merged on green CI, reported -->
## Paper Report on Expectancy Surface Across Parameter Grids

Kernel sources contain multiple paper-only modules for fitness evaluation and backtesting. Files such as paper_fitness.c, paper_kraken.c, kraken_fitness.c, evolve.c, and fitness_drawdown.c implement rolling beta checks, maximum drawdown, and kelly variants. These modules operate exclusively on historical or synthetic data sets with no live execution paths. 

The expectancy surface study examines how profit factor and win rate vary across grids of parameters including volatility thresholds, session filters, and position scaling factors. Functions in paper_risk.c and paper_position_manager.c supply the risk budget and partial profit logic used to generate surface points. Monte carlo routines in cios_monte_carlo.c and strategy_robustness.c provide robustness samples that feed the surface calculation. All computations remain within test vectors and walk-forward sessions defined in test_walkforward.c and batch_walkforward.c. 

No mainnet activity, real wallets, or external keys appear in any of these components. Output consists of numeric fitness values suitable for offline analysis only. The resulting surface maps allow identification of stable regions before any further paper validation steps.
