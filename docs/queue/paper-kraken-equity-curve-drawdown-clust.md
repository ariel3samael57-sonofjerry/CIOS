# Paper Kraken Equity Curve Drawdown Clust

<!-- drafted by the CIOS dev queue (job #4946, model tier large); merged on green CI, reported -->
## Paper Kraken: Equity-curve drawdown clustering report

This paper-only post-backtest analysis examines equity curve drawdowns from the Kraken harness. Thirty-day rolling windows supply the input series. Drawdown clusters are formed by grouping consecutive periods where peak-to-trough declines exceed internal thresholds. The procedure runs entirely inside the test harness and produces summary statistics on cluster length, frequency, and recovery intervals. All steps stay within simulated boundaries. No live orders, real wallets, or external keys are involved at any point. The cios-model executes the clustering task via the ordered fallback chain of gemini, groq, openrouter, and local execution. Output consists of plain text tables that list cluster start dates, durations, and maximum depths. These tables support later parameter tuning inside additional paper runs. The entire workflow remains additive and confined to the documented test environment.
