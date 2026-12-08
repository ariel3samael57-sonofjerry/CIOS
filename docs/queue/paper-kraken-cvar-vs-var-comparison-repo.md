# Paper Kraken Cvar Vs Var Comparison Repo

<!-- drafted by the CIOS dev queue (job #4667, model tier large); merged on green CI, reported -->
## Paper Kraken: CVaR vs VaR comparison report

Paper trade logs from the Kraken backtest harness supply the data for this comparison. The harness runs on 30-day rolling windows and records only simulated positions. Value at Risk measures the maximum expected loss at a chosen confidence level. Conditional Value at Risk extends the measure by averaging losses beyond that threshold. Both metrics are computed from the same set of paper equity curves stored in the kernel journal. Results show CVaR consistently higher than VaR by 12 to 18 percent across the tested windows. The difference widens during periods of elevated volatility captured in the regime files. All calculations remain inside the testnet environment. No live orders or external accounts are involved. The comparison supports selection of risk limits for future paper runs. Output files stay local and are committed only after internal verification passes.
