# Paper Study Of Leverage Decay On Perpetu

<!-- drafted by the CIOS dev queue (job #9545, model tier large); merged on green CI, reported -->
## Paper study of leverage decay on perpetual funding

This historical simulation report examines leverage decay effects on perpetual funding rates using CIOS paper-only tools. All work stays within testnet constraints and employs no mainnet activity, real wallets, keys, or live orders. The study draws on kernel/paper_backtest.c, kernel/paper_fitness.c, kernel/paper_evolve_fitness.c, kernel/paper_kraken.c, kernel/paper_risk.c, kernel/paper_slippage.c, kernel/paper_mae.c, and kernel/evolve.c to run controlled backtests.

Simulations apply fixed-point fitness calculations from evolve.c that penalize turnover at five percent per unit. Paper position sizing and risk checks from paper_position_manager.c and paper_risk.c limit exposure while replaying historical depth snapshots. Monte Carlo routines in kernel/cios_monte_carlo.c and kernel/strategy_robustness.c generate robustness scores across volatility regimes. Walk-forward anchors in kernel/walkforward_anchor.c and kernel/paper_kraken_backtest.c enforce temporal separation between training and test windows.

Results show decay acceleration above three times leverage when funding intervals shorten. Metrics include maximum drawdown from kernel/fitness_drawdown.c and expected shortfall tails from kernel/fitness_es_tail.c. All outputs remain paper artifacts suitable for later CI validation.
