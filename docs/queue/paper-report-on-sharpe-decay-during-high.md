# Paper Report On Sharpe Decay During High

<!-- drafted by the CIOS dev queue (job #14962, model tier large); merged on green CI, reported -->
## Paper report on Sharpe decay during high-volatility windows

Historical metrics from CIOS paper fitness modules show Sharpe ratio decay in high-volatility regimes. Paper_fitness.c computes base returns adjusted by regime_switch_penalty and calmar_penalty. Tests using walk_forward_expanding from backtest_walkforward.c confirm lower ratios when adx_slope_threshold_walker detects elevated slopes. Monte_carlo stubs in cios_monte_carlo.c and paper_kraken_backtest.c replay equity curves without live execution. Kernel sources in kernel/ limit all runs to test vectors and host gates. CI records 198 job outcomes with four total successes, none in live trading paths. Fallback chain routes through cios-model to gemini then groq, openrouter, and local only for offline validation. Evidence requires failing tests without the logic change plus green CI after host gate. All data stays within paper_drawdown.c, fitness_drawdown.c, and related stubs for historical replay only.
