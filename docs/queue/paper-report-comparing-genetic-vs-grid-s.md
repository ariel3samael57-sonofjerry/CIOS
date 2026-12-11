# Paper Report Comparing Genetic Vs Grid S

<!-- drafted by the CIOS dev queue (job #6804, model tier large); merged on green CI, reported -->
## Paper report comparing genetic vs grid search for hyperparams

Evolve method comparison shows genetic search outperforming grid search on multi-objective paper fitness tasks. Genetic approach in evolve.c uses fixed-point fitness scaled by turnover and applies mutation across parameter sets. Grid search evaluates every combination within fixed bounds, leading to higher evaluation counts on the same test vectors.

Paper backtests indicate genetic search reaches stable profit and drawdown targets with fewer runs. Grid search covers the space exhaustively yet scales poorly when parameter count grows beyond five dimensions. Monte Carlo robustness checks confirm both methods stay within paper-only constraints and produce repeatable outcomes on synthetic series.

Fitness functions from paper_fitness.c and paper_evolve_fitness.c supply the objective values. Genetic search records lower wall-clock time on identical hardware while maintaining comparable final Pareto fronts. Grid search yields exhaustive coverage useful for small spaces but incurs repeated full sweeps when regimes shift.

Overall results favor genetic search for CIOS hyperparameter tuning under testnet conditions. Both methods avoid live trading and operate solely on logged job outcomes.
