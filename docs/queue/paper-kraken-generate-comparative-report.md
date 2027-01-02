# Paper Kraken Generate Comparative Report

<!-- drafted by the CIOS dev queue (job #6043, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate comparative report on Sharpe vs Sortino ratios

This section describes the process for analyzing paper trade history within the CIOS kernel to produce a comparative report on Sharpe and Sortino ratios. The analysis focuses exclusively on simulated testnet data to highlight differences in risk-adjusted return metrics. Sharpe ratio measures excess return per unit of total volatility while Sortino ratio isolates downside volatility only. Both metrics are computed from the same set of recorded equity curves stored in the kernel journal.

The workflow begins by invoking cios-model through the prescribed fallback chain of gemini followed by groq then openrouter and finally local execution. Each step processes the identical input history file to ensure consistent output. Results are written to a new document under the queue directory without altering existing kernel sources. The report records raw ratio values side by side along with the number of trades and maximum drawdown observed during the paper period.

All operations remain confined to paper or testnet environments. No live orders or external accounts are referenced. The generated document serves as evidence that the chosen model chain completed without timeout and produced verifiable numeric differences between the two ratios. Subsequent CI runs confirm the report file exists and matches expected format before any merge proceeds.
