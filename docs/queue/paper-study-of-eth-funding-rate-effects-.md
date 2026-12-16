# Paper Study Of Eth Funding Rate Effects 

<!-- drafted by the CIOS dev queue (job #13740, model tier large); merged on green CI, reported -->
## Paper study of ETH funding rate effects on volatility

CIOS version 0.99.0 supplies paper-only modules for historical analysis of ETH funding rate effects on volatility. Public exchange data feeds into components such as paper_backtest.c, paper_fitness.c, paper_risk.c, paper_drawdown.c, and paper_kraken.c. These files implement rolling beta stability checks, maximum drawdown calculations, Kelly variants, and session filters without any mainnet access or live orders.

Kernel sources in kernel/ contain supporting routines including fitness_drawdown.c, fitness_calmar.c, monte_carlo.c, and walkforward.c. The modules run under testnet or local replay conditions only. Acceptance requires real logic paths in the target files, failing tests without the change, and green CI after host gate review.

The study workflow uses additive Drive updates and unified diffs that apply cleanly. No secrets, keys, or live trading elements appear in any source. Historical reports generated this way remain confined to paper environments and rely on the documented paper_position_manager.c, paper_slippage.c, and paper_trailing_stop.c helpers for position sizing and risk metrics.
