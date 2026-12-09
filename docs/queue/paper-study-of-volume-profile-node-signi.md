# Paper Study Of Volume Profile Node Signi

<!-- drafted by the CIOS dev queue (job #5084, model tier large); merged on green CI, reported -->
## Paper study of volume profile node significance on daily pivots

Market structure analysis in CIOS relies on paper-only modules for backtesting and fitness evaluation. Kernel sources include paper_backtest.c for mean-reversion studies, paper_fitness.c for downside deviation metrics, paper_regime.c for ADX threshold logic, and pivot_point_reversal.c for reversal detection. These components operate under the constraint of testnet or simulated data only.

Volume profile nodes are examined through walkforward.c and walkforward_anchor.c to assess significance on daily pivots without live execution. Related stubs such as pareto.c and pareto_refine.c support multi-objective weight refinement. The evolve.c and paper_evolve_fitness.c files provide the framework for regime-strat and robustness checks via monte_carlo.c.

All analysis remains additive within the kernel tree. Changes require green CI before merge and must pass host gate validation. No real orders or wallets are involved at any stage. The study focuses on node clustering impact using existing paper risk and prune utilities to maintain strict separation from production paths.
