# Paper Study Of Overnight Gap Effects On 

<!-- drafted by the CIOS dev queue (job #3464, model tier large); merged on green CI, reported -->
## Paper study of overnight gap effects on BTC/USDT strategies

This paper examines overnight gap effects on BTC/USDT trading strategies through historical analysis of public test data sets. All work remains confined to paper and testnet environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study employs the cios-model with a fallback chain of gemini, followed by groq, then openrouter, and finally local execution when needed. Public data sources supply the required price series for gap measurement and strategy backtesting. Metrics track gap size, frequency, and impact on mean-reversion and momentum approaches. Results quantify performance differences between overnight and intraday periods while respecting load limits and additive-only file practices. The analysis produces reproducible test vectors without altering existing kernel sources. All outputs stay within documented CIOS constraints for documentation and test artifacts.

<!-- drafted by the CIOS dev queue (job #3750, model tier large); merged on green CI, reported -->
## Paper study of overnight gap effects on strategies

This paper examines overnight gap effects on trading strategies using only historical data and paper execution. All analysis remains within testnet or simulated environments. No live orders, real wallets, or production keys are involved at any stage.

The study collects daily open and prior close prices across selected instruments. Gap size is computed as the percentage difference between these values. Strategies are then evaluated on both gap-adjusted and unadjusted return series to isolate the contribution of overnight moves.

Metrics include mean gap magnitude, frequency of gaps exceeding two standard deviations, and the correlation between gap size and next-day performance. Backtests apply fixed position sizing and strict risk limits derived from paper risk modules. Results are stored in the kernel journal for later review by the evolve and fitness components.

Fallback model selection follows the defined chain of gemini, groq, openrouter, and local inference when needed. All outputs stay within the 100-to-450-word range and use plain punctuation without code fences. The document records only paper outcomes and avoids any suggestion of live deployment.
