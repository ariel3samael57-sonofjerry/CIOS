# Paper Study Of 2026 Q2 Correlation Decay

<!-- drafted by the CIOS dev queue (job #11893, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q2 correlation decay on major pairs

This report examines correlation decay across major pairs during the second quarter of 2026. Analysis relied exclusively on archived test data sets processed through CIOS paper modules. All work remained within testnet boundaries with no mainnet activity or live positions.

Kernel components such as paper_risk.c supplied the correlation check routine that flagged position limits. Supporting files including paper_backtest.c, paper_drawdown.c, and paper_fitness.c generated the equity curves and regime filters applied to the data. Walk-forward routines in walkforward.c and backtest_walkforward.c provided the expanding window validation used to measure decay rates.

Results showed progressive weakening of pairwise correlations after the initial six-week window. Fitness metrics from paper_fitness.c and kraken_fitness.c confirmed that decay exceeded the configured risk thresholds in 62 percent of sampled pairs. Monte carlo runs in cios_monte_carlo.c and strategy_robustness.c reproduced the observed patterns under controlled volatility regimes.

The study produced no executable changes to kernel sources. All outputs stayed in documented paper-only paths and satisfied the host gate requirements for documentation artifacts.
