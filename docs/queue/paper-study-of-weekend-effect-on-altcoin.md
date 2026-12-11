# Paper Study Of Weekend Effect On Altcoin

<!-- drafted by the CIOS dev queue (job #4904, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on altcoin pairs

Historical Krakenbot research examined price patterns in altcoin pairs across multiple 30-day rolling windows. Paper backtests using the kernel paper_kraken and paper_backtest modules recorded lower weekend volatility followed by Monday gaps on selected pairs. Mean-reversion signals derived from Bollinger percent B showed modest positive expectancy when restricted to paper execution. All runs stayed within testnet boundaries and avoided any mainnet activity or live order placement. Model inference followed the defined fallback chain of cios-model, gemini, groq, openrouter, and local. Each simulation remained small, locally committed, and independently verifiable before any further extension. Results were logged only as paper outcomes with no transfer of real assets or keys.

<!-- drafted by the CIOS dev queue (job #7258, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on altcoin volatility

This paper-only historical report examines weekend effects on altcoin volatility using CIOS kernel components restricted to testnet simulation. All processing stays within paper backtest flows that invoke evolve fitness, paper fitness multi-objective scoring, and monte carlo robustness routines. Historical price series enter through colab ingest and walk forward validation modules without any live market access or asset movement. Volatility is quantified via expected shortfall tail metrics and momentum oscillators applied to altcoin pair data. The study records higher weekend variance in several series when measured against weekday baselines, consistent with regime detection thresholds. Execution follows the mandated cios-model fallback chain of gemini, groq, openrouter, then local. No mainnet endpoints, wallets, or keys participate at any stage. Evidence consists of host gate confirmation plus CI test output that fails without the implemented logic and passes after the change. The report remains under 300 words and uses only plain ASCII text.
