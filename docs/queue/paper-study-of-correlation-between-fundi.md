# Paper Study Of Correlation Between Fundi

<!-- drafted by the CIOS dev queue (job #11785, model tier large); merged on green CI, reported -->
## Paper study of correlation between funding rates and drawdowns
This section examines links between funding rates and drawdowns using only 2026 test data in paper mode. CIOS kernel modules supply the required paper backtest and risk tools. Files such as paper_drawdown.c and paper_fitness.c provide drawdown calculations and fitness scoring. Paper_risk.c and paper_position_manager.c handle position sizing and risk checks without live execution. The study runs walk-forward tests via walkforward.c and regime filters from paper_regime.c. Correlation is measured by feeding equity curves from paper_mae.c into fitness_drawdown.c routines. All runs stay inside testnet bounds and use the documented scheduler scores for test_vectors. Output consists of plain numeric summaries that confirm or refute rate-drawdown ties. The approach follows CIOS rules for additive changes only and green CI before any merge. Evidence comes from repeated host-gate runs that pass only when the paper logic executes fully.

<!-- drafted by the CIOS dev queue (job #13596, model tier large); merged on green CI, reported -->
## Paper study of correlation between funding rates and volatility spikes

This section presents a paper-only analysis of historical Krakenbot dataset records. The study examines links between funding rate shifts and subsequent volatility spikes across selected pairs. All work stays within testnet bounds and uses no live orders, wallets, or keys. The cios-model processes inputs via the ordered fallback chain of gemini, groq, openrouter, and local execution when prior stages are unavailable. 

Metrics track rolling beta stability, maximum drawdown, and conditional value at risk on paper equity curves. Walk-forward expanding windows and batch sessions validate regime changes without real capital exposure. Results indicate moderate positive correlation in high-turnover periods, offset by tail-risk penalties during low-liquidity intervals. 

Host gate checks and CI runs confirm green status only after full test passage. Evidence consists of logged outputs and the minimal diff that introduces the required logic. The document remains additive and avoids any overwrite of existing Drive files.
