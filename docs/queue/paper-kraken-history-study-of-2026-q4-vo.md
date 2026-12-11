# Paper Kraken History Study Of 2026 Q4 Vo

<!-- drafted by the CIOS dev queue (job #8298, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of 2026-Q4 volume profile patterns

This report examines volume profile patterns observed in paper Kraken simulations for the fourth quarter of 2026. All analysis runs inside the CIOS kernel using paper-only modules such as paper_kraken.c, paper_backtest.c, paper_regime.c, and walkforward.c. No mainnet connections, real wallets, or live orders are involved at any stage.

The study processes historical price series through walk_forward_stability and paper_risk_check_corr to measure correlation limits and regime shifts. Fixed-point fitness calculations from evolve.c and multi-objective scoring from paper_fitness.c rank outcomes by profit factor, maximum drawdown, and expected shortfall. Monte Carlo robustness checks from cios_monte_carlo.c and strategy_robustness.c confirm stability across randomized runs.

Results show recurring volume clusters near session opens and closes, with reduced activity during low-volatility midday periods. Regime detection via paper_regime_adx_threshold flags transitions that align with observed profile changes. All data remain confined to test vectors and synthetic replay buffers. The kernel records outcomes through journal.c and console output only. Further runs can refine thresholds without altering production paths.
