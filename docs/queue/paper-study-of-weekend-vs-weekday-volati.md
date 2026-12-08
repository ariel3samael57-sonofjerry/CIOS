# Paper Study Of Weekend Vs Weekday Volati

<!-- drafted by the CIOS dev queue (job #4111, model tier large); merged on green CI, reported -->
## Paper study of weekend vs weekday volatility clustering on ETH/USDT

This section outlines a pure historical analysis of volatility patterns in ETH/USDT price data. The study examines clustering effects by comparing weekend periods against weekday intervals using archived market records only. All computations remain on paper or testnet environments with no live execution paths.

The workflow invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution if needed. Input consists of timestamped price series segmented into seven-day cycles. Metrics focus on realized variance, autocorrelation of squared returns, and regime persistence counts. Weekend samples cover Friday close to Sunday close; weekday samples cover Monday open to Friday close. Results are aggregated across multiple calendar years to reduce single-period bias.

Output tables report mean volatility ratios, standard deviations of those ratios, and counts of statistically significant clusters at standard thresholds. No trading signals, wallet references, or mainnet actions appear. The document records only summary statistics and method notes suitable for later review or extension under the same constraints.
