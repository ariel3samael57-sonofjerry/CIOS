# Paper Only Fitness Function Ablation Stu

<!-- drafted by the CIOS dev queue (job #5527, model tier large); merged on green CI, reported -->
## Paper-only: Fitness function ablation study report

This report examines fitness function variants for paper strategy evaluation in CIOS version 0.99.0. Sources limited to kernel/paper_fitness.c, kernel/paper_evolve_fitness.c, kernel/fitness_calmar.c, kernel/paper_backtest.c, kernel/paper_kraken.c, kernel/paper_risk.c, kernel/paper_regime.c, kernel/pareto.c, and kernel/pareto_refine.c. All work remains testnet or paper only. No mainnet activity, wallets, or live orders occur.

Downside deviation, Calmar weighting, and regime ADX thresholds form core components. Ablation removes one function at a time while holding others fixed. Monte Carlo runs and walk-forward anchors measure outcome stability across 30-day windows. Pareto refinement tracks multi-objective trade-offs without altering source files.

Results stay within documented line counts and static structures. Changes remain additive and local. Scheduler metrics favor test_vectors over other kinds. Further runs use the specified model fallback chain. All outputs respect load guards and avoid redundant computation.
