# Paper Study Of Weekend Effect On Altcoin

<!-- drafted by the CIOS dev queue (job #4904, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on altcoin pairs

Historical Krakenbot research examined price patterns in altcoin pairs across multiple 30-day rolling windows. Paper backtests using the kernel paper_kraken and paper_backtest modules recorded lower weekend volatility followed by Monday gaps on selected pairs. Mean-reversion signals derived from Bollinger percent B showed modest positive expectancy when restricted to paper execution. All runs stayed within testnet boundaries and avoided any mainnet activity or live order placement. Model inference followed the defined fallback chain of cios-model, gemini, groq, openrouter, and local. Each simulation remained small, locally committed, and independently verifiable before any further extension. Results were logged only as paper outcomes with no transfer of real assets or keys.
