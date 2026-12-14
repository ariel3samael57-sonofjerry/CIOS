# Paper Study Of Drawdown Duration Statist

<!-- drafted by the CIOS dev queue (job #10362, model tier large); merged on green CI, reported -->
## Paper study of drawdown duration statistics on BTC

The CIOS kernel supplies paper-only modules for examining drawdown duration statistics on BTC equity curves. fitness_drawdown.c implements cios_max_drawdown to measure peak-to-trough intervals from simulated sequences. paper_fitness.c and paper_mae.c extend this with mean absolute error penalties and regime filters that operate on historical replay data. monte_carlo.c and cios_monte_carlo.c generate synthetic paths for duration distribution estimates under controlled test conditions. walkforward.c and backtest_walkforward.c anchor the analysis to expanding windows without any live orders. All processing stays inside kernel fitness and risk routines such as paper_risk.c and fitness_calmar.c. Results feed into evolve.c for fitness scoring limited to milli-unit fixed-point arithmetic. The approach yields reproducible duration histograms from paper backtests alone.
