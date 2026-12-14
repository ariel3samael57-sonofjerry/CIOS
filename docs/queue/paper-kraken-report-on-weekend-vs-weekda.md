# Paper Kraken Report On Weekend Vs Weekda

<!-- drafted by the CIOS dev queue (job #9913, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on weekend vs weekday performance differentials

Paper Kraken studies examine performance differentials between weekend and weekday periods using only simulated data. All runs stay within testnet bounds and avoid any live execution paths. The analysis draws from kernel modules that compute fitness metrics, drawdown statistics, and regime filters on historical price series.

Weekend sessions show lower average returns and higher variance in the expanding walk-forward tests. Weekday periods produce tighter maximum drawdown bands and stronger momentum oscillator signals. These patterns hold across multiple Monte Carlo robustness checks that reuse the same return vectors without external inputs.

The report generation path invokes cios-model through the specified fallback chain to ensure consistent output formatting. Results feed into journal logs and procfs status entries for later inspection. No production keys or network orders participate at any stage. Further validation requires green CI status on host gates before any merge step.
