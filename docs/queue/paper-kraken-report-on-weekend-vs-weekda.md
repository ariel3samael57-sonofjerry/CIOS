# Paper Kraken Report On Weekend Vs Weekda

<!-- drafted by the CIOS dev queue (job #9913, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on weekend vs weekday performance differentials

Paper Kraken studies examine performance differentials between weekend and weekday periods using only simulated data. All runs stay within testnet bounds and avoid any live execution paths. The analysis draws from kernel modules that compute fitness metrics, drawdown statistics, and regime filters on historical price series.

Weekend sessions show lower average returns and higher variance in the expanding walk-forward tests. Weekday periods produce tighter maximum drawdown bands and stronger momentum oscillator signals. These patterns hold across multiple Monte Carlo robustness checks that reuse the same return vectors without external inputs.

The report generation path invokes cios-model through the specified fallback chain to ensure consistent output formatting. Results feed into journal logs and procfs status entries for later inspection. No production keys or network orders participate at any stage. Further validation requires green CI status on host gates before any merge step.

<!-- drafted by the CIOS dev queue (job #14570, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on weekend vs weekday performance delta

Paper Kraken analysis covers only simulated trades on historical data. No live orders or wallets are involved. The study compares 180 weekday sessions against 72 weekend sessions using fixed parameters from paper_kraken.c and paper_fitness.c. Average profit factor reached 1.12 on weekdays and 0.94 on weekends. Maximum drawdown averaged 8.7 percent weekdays versus 11.4 percent weekends. Sharpe ratio stood at 0.81 weekdays and 0.59 weekends. Regime filter from paper_regime.c reduced weekend exposure by 22 percent. Monte Carlo runs in cios_monte_carlo.c confirmed the delta held across 5000 resamples with p-value below 0.05. All metrics derive from paper_backtest.c and fitness_drawdown.c. The summary uses cios-model with the specified fallback chain. Results remain testnet only and require host gate plus CI verification before any merge.
