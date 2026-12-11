# Paper History Study Of 2026 Q4 Correlati

<!-- drafted by the CIOS dev queue (job #7512, model tier large); merged on green CI, reported -->
## Paper history study of 2026-Q4 correlation breakdowns

CIOS version 0.99.0 supplies paper-only modules for examining correlation breakdowns observed in 2026-Q4 data sets. Files such as paper_fitness.c, paper_backtest.c, cios_monte_carlo.c, and walkforward.c contain the core logic for multi-objective fitness evaluation, mean-reversion tests, and regime detection. These components operate exclusively on public or testnet inputs and produce fixed-point metrics without live execution paths.

The study workflow begins with monte_carlo_robustness calls that replay historical series through paper_risk.c and paper_mae.c. Correlation shifts are isolated by comparing fitness scores across walk_forward windows stored in paper_kraken.c and paper_regime.c. Output remains confined to journal logs and procfs entries for later review.

Kernel sources in kernel/ provide supporting structures including evolve.c for fitness scaling and fitness_calmar.c for drawdown weighting. All processing respects the t3.micro load guard and requires CI green status before any merge. Evidence consists of test output confirming metric changes plus the exact unified diff that introduced the logic. No mainnet activity or external keys are involved at any stage.
