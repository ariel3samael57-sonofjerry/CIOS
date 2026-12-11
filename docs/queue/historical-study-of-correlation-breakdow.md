# Historical Study Of Correlation Breakdow

<!-- drafted by the CIOS dev queue (job #7198, model tier large); merged on green CI, reported -->
## Historical study of correlation breakdown events

CIOS version 0.99.0 supplies paper-only modules for examining correlation breakdown events in simulated market regimes. The kernel sources in kernel/ include paper_backtest.c, paper_fitness.c, monte_carlo.c, and walkforward.c. These components run fixed-point calculations and multi-objective fitness scoring on historical series without live execution paths.

Paper regime detection uses ADX thresholds and mean-reversion signals stored in paper_regime.c and synth_mean_reversion.c. Monte Carlo robustness tests in kernel/cios_monte_carlo.c and strategy_robustness.c generate synthetic runs that isolate breakdown periods. Results feed into fitness metrics such as Calmar weight and expected shortfall tail measures.

All evaluation stays inside testnet boundaries. Kernel journal and observe rings record outcomes for later review. No external network calls or wallet operations occur. The design supports repeated offline replay on t3.micro class hardware while respecting load limits.
