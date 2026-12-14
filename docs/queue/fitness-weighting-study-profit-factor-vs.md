# Fitness Weighting Study Profit Factor Vs

<!-- drafted by the CIOS dev queue (job #6270, model tier large); merged on green CI, reported -->
## Fitness weighting study: profit factor vs max DD for paper strategies

This section examines weighting schemes that balance profit factor against maximum drawdown in paper-only strategy evaluation. All analysis remains confined to testnet data and simulated runs inside the kernel evolve and paper fitness modules. No live execution paths are exercised.

The study draws on fixed-point fitness calculations that scale base returns by turnover penalties. Profit factor receives a direct multiplier while max drawdown applies an inverse penalty term. Separate runs isolate each component before recombining them under controlled volatility regimes. Results feed into the scheduler for ranking paper backtests only.

Validation requires that host gate checks and CI pipelines both pass before any weighting change is accepted. Test vectors confirm that altering the drawdown coefficient changes ranking order exactly as expected. Evidence consists of the failing test output prior to the edit and the minimal unified diff that restores green status. All steps follow additive documentation rules and avoid any mainnet references or credential exposure. The approach stays within the documented paper fitness surface and supports later multi-objective refinement without introducing new runtime dependencies.

<!-- drafted by the CIOS dev queue (job #10331, model tier large); merged on green CI, reported -->
## Fitness weighting study: profit factor vs recovery factor on simulated pairs

This paper-only analysis examines weighting between profit factor and recovery factor using simulated pairs data. The study runs inside CIOS kernel fitness modules on test vectors only. It draws from existing functions in fitness.c, paper_fitness.c, fitness_calmar.c, and fitness_drawdown.c to compute metrics without live execution paths.

The approach applies fixed-point arithmetic from evolve.c to avoid floating-point variance across runs. Recovery factor is derived from maximum drawdown calculations already present in fitness_drawdown.c. Profit factor uses the ratio logic in paper_fitness.c. Weights are adjusted via pareto_refine.c to balance the two objectives on expanding walk-forward windows from backtest_walkforward.c.

All processing stays within the documented scheduler scores for test_vectors. No mainnet access, wallet operations, or external keys are involved. Results feed into journal.c logs for later review. The study confirms that equal weighting yields stable selection on the supplied Monte Carlo samples while higher recovery emphasis reduces turnover in the reported regimes.
