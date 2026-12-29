# Study Of Drawdown Distributions In Paper

<!-- drafted by the CIOS dev queue (job #17377, model tier mid); merged on green CI, reported -->
## [requeue #8498] Study of drawdown distributions in paper-evolve candidates

This section reviews drawdown distributions across paper-evolve candidates to support fitness function tuning. Analysis draws on kernel/paper_drawdown.c for equity peak and limit checks, kernel/fitness_drawdown.c for cios_max_drawdown calculations, and kernel/paper_mae.c for related mean absolute error metrics. Additional inputs come from kernel/monte_carlo_drawdown.c and kernel/fitness_calmar.c to quantify tail behavior under paper-only regimes. The review examines how maximum drawdown correlates with returns and volatility in kernel/paper_fitness.c structures. Distributions are generated from walkforward sessions in kernel/walkforward.c and regime filters in kernel/paper_regime.c. Results guide adjustments to multi-objective fitness weights without altering host gates or CI thresholds. All work remains confined to test vectors and paper backtests. Evidence requires failing tests prior to any logic addition, followed by green CI runs on the updated paths.
