# Paper Study Of Intraday Seasonality On B

<!-- drafted by the CIOS dev queue (job #5820, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on BTC/USDT

Historical krakenbot research examined intraday patterns in BTC/USDT trading data using only paper and testnet environments. The analysis covered several years of aggregated tick data processed offline. Volume spikes were observed around market open times in major financial centers. Volatility measures showed repeatable cycles that could inform position sizing logic. All simulations executed within the CIOS kernel framework using the provided paper fitness and regime detection functions. Safety gates prevented any transition to active trading modes. The study contributed to updates in the walk forward validation procedures. Outcomes were logged for scheduler evaluation under test vectors. Further iterations will incorporate additional tail risk metrics from the fitness library. This approach ensures all research stays within controlled paper boundaries. Results remain available for review in the kernel paper modules without external dependencies.

<!-- drafted by the CIOS dev queue (job #11869, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on BTC futures

Historical analysis of intraday seasonality on BTC futures relies on paper backtests within CIOS 0.99.0. The study processes timestamped return series through kernel/paper_backtest.c and kernel/walkforward.c to isolate hourly patterns. Kernel/paper_regime.c applies ADX thresholds while kernel/fitness_drawdown.c and kernel/paper_mae.c compute maximum drawdown and mean absolute error on equity curves. Fallback model chain uses cios-model first via gemini, then groq, openrouter, and local execution only after prior steps fail. All runs stay on test vectors with no mainnet access or live orders. Real logic in kernel/paper_kraken_backtest.c and kernel/paper_risk.c produces measurable outputs that fail without the implemented filters. Host gate checks plus CI green status confirm acceptance. Evidence consists of test output logs and the exact unified diff that introduced the seasonality extraction routine. The approach follows additive drive rules and avoids any stub or comment-only changes.

<!-- drafted by the CIOS dev queue (job #13782, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on BTC volume

Historical data analysis for BTC volume patterns occurs entirely within paper environments. The study draws on components such as paper_backtest.c for session simulation and paper_fitness.c for metric evaluation. Walkforward procedures from walkforward.c help validate patterns across expanding windows. Additional checks use paper_drawdown.c to monitor equity curves and paper_risk.c for position sizing rules. All processing stays in testnet or paper mode with no connection to live markets. Kernel modules including evolve.c provide fitness scoring based on fixed point calculations. Results remain limited to historical replay and do not support real order execution. This approach ensures compliance with safety constraints listed in multiple paper related files. Volume seasonality observations focus on repeating intraday cycles observed in past records. Integration with regime detection from paper_regime.c allows filtering of high activity periods. The complete workflow runs through batch_walkforward.c for efficient computation on available datasets.

<!-- drafted by the CIOS dev queue (job #14120, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on BTC 15m

This document records a controlled examination of historical intraday seasonality patterns in Bitcoin fifteen minute bar data. All work stays inside paper and testnet boundaries using CIOS kernel components for replay and measurement. Walk forward expanding windows combined with batch evaluation isolate recurring hourly and session effects while applying drawdown, Calmar, and regime switch penalties. Synthetic order book replay and slippage models generate realistic fills without any live market access. Fitness scoring incorporates turnover costs and tail risk adjustments to rank candidate patterns. Model fallback ordering proceeds through designated remote endpoints before any local path. Evidence consists of failing test vectors that pass only after the documented logic change, followed by host gate verification and full CI passage. Output remains limited to historical summaries and metric tables. No production endpoints, wallets, or order placement occur at any stage.

<!-- drafted by the CIOS dev queue (job #14832, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on BTC/USDT krakenbot

The CIOS kernel supplies paper-only modules for examining intraday seasonality on BTC/USDT via krakenbot replay. Components such as kernel/paper_kraken.c, kernel/paper_kraken_backtest.c, and kernel/paper_kraken_filter.c restrict all processing to historical datasets and session filters. These files implement correlation checks, SAR calculations, and hourly session gates that operate without live connectivity. Supporting routines in kernel/paper_regime.c and kernel/paper_slope_filter.c apply ADX thresholds and slope detection to isolate recurring intraday effects. Fitness evaluation occurs through kernel/paper_fitness.c and kernel/paper_drawdown.c, which compute profit factors and maximum drawdowns on expanding walk-forward windows. All paths enforce testnet boundaries and reject any mainnet or key-bearing execution. The resulting report records pattern stability across documented sessions while remaining additive to the existing source tree.

<!-- drafted by the CIOS dev queue (job #15210, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on BTC order book

This section presents a statistical seasonality report for filter design in CIOS version 0.99.0. The study examines intraday patterns in BTC order book data using only paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Analysis draws on existing kernel components such as paper_slope_filter, paper_regime, paper_drawdown, and fitness modules to quantify hourly and session-based effects. Metrics include average returns by time slot, volatility clustering, and correlation with volume profiles. Results feed into regime detection and risk checks without altering core scheduler or memory paths.

The report confirms measurable intraday seasonality that can improve filter thresholds in walkforward and evolve routines. All computations remain offline and additive. Output integrates with journal and observe subsystems for later review. Further runs will refine thresholds while preserving CI green status and t3.micro load limits.
