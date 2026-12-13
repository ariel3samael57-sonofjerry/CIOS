# Paper Kraken Backtest Study Of Overnight

<!-- drafted by the CIOS dev queue (job #9098, model tier large); merged on green CI, reported -->
## Paper Kraken: Backtest study of overnight gap risk on BTC pairs

This paper-only historical analysis examines overnight gap risk on BTC pairs using CIOS kernel components. The study relies on paper_kraken_backtest.c for session filtering via filter_session_hourly and integrates paper_backtest.c for mean-reversion logic. Related modules supply fitness evaluation through paper_fitness.c and paper_kraken.c along with drawdown measurement from fitness_drawdown.c and paper_mae.c.

All processing stays within test vectors and simulated regimes. Monte carlo robustness checks from cios_monte_carlo.c and strategy_robustness.c quantify variance across runs. Risk limits draw from paper_risk.c and paper_position_manager.c while regime detection uses paper_regime.c. No live orders or external data leave the kernel environment.

The workflow applies walk_forward_expanding from backtest_walkforward.c to expand training windows and measures stability with walkforward_anchor.c. Output remains confined to journal logs and console reports. Results feed into evolve.c for fixed-point fitness scoring without altering source files. The approach records gap exposure metrics under controlled historical replay only.
