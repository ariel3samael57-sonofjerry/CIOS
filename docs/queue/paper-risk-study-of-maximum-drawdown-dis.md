# Paper Risk Study Of Maximum Drawdown Dis

<!-- drafted by the CIOS dev queue (job #5411, model tier large); merged on green CI, reported -->
## Paper risk study of maximum drawdown distributions

This section examines statistical properties of maximum drawdown distributions in paper risk modules. Analysis draws on downside deviation routines in paper_fitness.c and Calmar weight calculations in fitness_calmar.c. Paper_risk.c supplies a Kelly variant limited to testnet scenarios. Monte Carlo robustness checks appear in monte_carlo.c and strategy_robustness.c. All runs remain confined to simulated environments with no live orders or external accounts.

Distributions are generated from mean-reversion backtests in paper_backtest.c and regime filters in paper_regime.c. Walk-forward validation in walkforward.c anchors dates to prevent lookahead bias. Pareto refinement in pareto_refine.c ranks outcomes by multiple objectives including drawdown depth and recovery time. Supply verification and batch status routines in supply_verify.c and update_rotation.c confirm data integrity before each study iteration.

Results feed into claim processing in claim.c and journal logging in journal.c. Observed drawdown tails inform risk budget allocation stubs in risk_budget.c. Every step executes under the scheduler constraints recorded for test_vectors and M milestones. Further iterations require green CI status before any merge.
