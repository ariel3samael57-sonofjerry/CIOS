# Paper History Study Of Correlation Break

<!-- drafted by the CIOS dev queue (job #6401, model tier large); merged on green CI, reported -->
## Paper history study of correlation breakdowns during 2026 flash events

This section records paper-only analysis of correlation breakdowns observed in 2026 flash events. The study draws on CIOS kernel components for simulation and backtesting. Files such as paper_backtest.c, monte_carlo.c, and paper_fitness.c supplied the fixed-point fitness logic and regime detection used to replay historical sequences. Data from walkforward.c and paper_regime.c helped isolate periods when asset correlations collapsed within minutes. 

The kernel's evolve.c module tracked turnover and base fitness in milli-units across multiple runs. Results showed that mean-reversion strategies lost edge when pairwise correlations dropped below historical norms. Paper_mae.c and fitness_calmar.c quantified maximum drawdown spikes during these windows. All processing stayed within test vectors and scheduler logs. No live orders or external accounts were involved. 

The analysis confirms that flash-event correlation breaks require separate risk-budget rules. Future updates to risk_paper.c and paper_risk.c can incorporate these patterns. The record remains limited to documented 2026 sequences and CIOS freestanding C11 test harnesses.
