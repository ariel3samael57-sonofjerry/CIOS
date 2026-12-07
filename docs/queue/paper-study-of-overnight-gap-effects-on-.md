# Paper Study Of Overnight Gap Effects On 

<!-- drafted by the CIOS dev queue (job #3464, model tier large); merged on green CI, reported -->
## Paper study of overnight gap effects on BTC/USDT strategies

This paper examines overnight gap effects on BTC/USDT trading strategies through historical analysis of public test data sets. All work remains confined to paper and testnet environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study employs the cios-model with a fallback chain of gemini, followed by groq, then openrouter, and finally local execution when needed. Public data sources supply the required price series for gap measurement and strategy backtesting. Metrics track gap size, frequency, and impact on mean-reversion and momentum approaches. Results quantify performance differences between overnight and intraday periods while respecting load limits and additive-only file practices. The analysis produces reproducible test vectors without altering existing kernel sources. All outputs stay within documented CIOS constraints for documentation and test artifacts.
