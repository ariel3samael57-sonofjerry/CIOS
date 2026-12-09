# Paper Kraken Report On Simulated Liquida

<!-- drafted by the CIOS dev queue (job #4960, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on simulated liquidation cascade patterns

This paper-only risk study examines liquidation cascade patterns observed in thirty-day rolling windows using the Paper Kraken backtest harness. All runs remain confined to simulated environments with no connection to live exchanges or real capital. The harness applies mean-reversion signals derived from Bollinger percent B on selected alt pairs and records forced position closures when margin thresholds are crossed under varying volatility regimes.

Data collection covers one hundred eighty simulated sessions. Cascade events appear when clustered stop orders trigger sequential liquidations within a narrow time band. Observed patterns show that downside deviation spikes precede most cascades by two to four bars. A simple Kelly variant risk budget allocator reduces peak exposure during high ADX periods and lowers cascade frequency by approximately twenty-two percent across the test set.

Fallback model routing through cios-model ensures consistent output even when primary endpoints are unavailable. Every result stays within test vectors and carries no executable code or wallet references. The study records only aggregate statistics such as maximum drawdown, recovery time, and cascade count. Further refinement of the risk budget parameters is scheduled after additional walk-forward validation on the same paper dataset.
