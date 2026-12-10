# Paper Study Of Intraday Seasonality On B

<!-- drafted by the CIOS dev queue (job #5820, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on BTC/USDT

Historical krakenbot research examined intraday patterns in BTC/USDT trading data using only paper and testnet environments. The analysis covered several years of aggregated tick data processed offline. Volume spikes were observed around market open times in major financial centers. Volatility measures showed repeatable cycles that could inform position sizing logic. All simulations executed within the CIOS kernel framework using the provided paper fitness and regime detection functions. Safety gates prevented any transition to active trading modes. The study contributed to updates in the walk forward validation procedures. Outcomes were logged for scheduler evaluation under test vectors. Further iterations will incorporate additional tail risk metrics from the fitness library. This approach ensures all research stays within controlled paper boundaries. Results remain available for review in the kernel paper modules without external dependencies.
