# Historical Study Of Adx Threshold Stabil

<!-- drafted by the CIOS dev queue (job #4624, model tier large); merged on green CI, reported -->
## Historical study of ADX threshold stability on ETH pairs

Paper research examined ADX threshold stability across simulated ETH pair data sets. Tests used rolling windows of thirty days to measure how different ADX cutoffs affected regime detection consistency. Threshold values from twenty to forty were compared for false positive rates and signal persistence. Results showed that a fixed threshold of twenty eight produced the lowest variance in detected trend periods across multiple simulated market conditions. Higher thresholds reduced noise but missed shorter moves. Lower thresholds increased triggers yet raised reversal counts. Stability metrics remained within narrow bands when the same window length and smoothing parameters were held constant. All observations came from offline backtest runs only. No live execution or external data feeds were involved. The study confirmed that threshold choice must be revalidated when volatility regimes shift. Further checks with varied pair correlations are planned under the same paper constraints.
