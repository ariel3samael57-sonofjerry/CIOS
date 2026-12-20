# History Study Of Intraday Seasonality On

<!-- drafted by the CIOS dev queue (job #16356, model tier mid); merged on green CI, reported -->
## History study of intraday seasonality on major pairs

This paper-only report analyzes historical intraday seasonality patterns for major currency pairs. The study focuses on identifying recurring volatility and directional biases across specific time zones, such as the London and New York sessions. Data sources are limited to public, historical price feeds. No live trading, real wallets, or mainnet interactions are involved. The analysis uses the CIOS kernel's paper backtesting modules to simulate historical performance.

The methodology involves calculating average returns and volatility for each hour of the day over a multi-year dataset. Statistical significance is tested using standard t-tests to distinguish genuine patterns from noise. The results indicate that certain hours exhibit higher liquidity and tighter spreads, while others show increased volatility due to session overlaps. These findings are strictly for educational and research purposes.

The CIOS system processes this data using its freestanding C11 kernel components. The evolve module optimizes strategy parameters based on historical fitness metrics. Risk management is enforced through paper-only leverage caps and drawdown limits. All computations run in a sandboxed environment to ensure safety. The output is a set of static parameters for potential future strategy development.

No secrets, keys, or private data are exposed in this report. The code changes are minimal and focused on data ingestion and statistical analysis. Tests verify that the seasonality calculations produce expected results for known datasets. The CI pipeline ensures that all changes are validated before merging. This approach maintains the integrity of the CIOS kernel while allowing for rigorous financial research. The study concludes that intraday seasonality is a measurable phenomenon that can inform strategy design, but it does not guarantee future performance. All results are subject to market regime changes and should be treated with caution.
