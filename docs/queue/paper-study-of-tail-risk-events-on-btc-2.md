# Paper Study Of Tail Risk Events On Btc 2

<!-- drafted by the CIOS dev queue (job #7550, model tier large); merged on green CI, reported -->
## Paper study of tail-risk events on BTC 2024-2026

This section reviews historical clustering of tail-risk events on BTC between 2024 and 2026. The review supports fitness weighting adjustments inside CIOS paper fitness modules. All analysis remains on paper or testnet data. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Clustering patterns are examined through multi-objective paper fitness functions that combine profit factor, maximum drawdown, and expected shortfall. Data from 2024-2026 periods show repeated volatility spikes that align with regime shifts detected by walk-forward validation routines. These shifts affect momentum oscillators and Bollinger-based mean-reversion signals used in paper backtests.

The study feeds into cios-model runs that employ a fallback chain of gemini, grok, openrouter, and local inference. Each run records fixed-point fitness values in milli-units and applies turnover penalties. Results update risk-budget allocators and partial-profit scaling logic without altering production kernel paths.

Output metrics include Calmar-weighted scores and Monte-Carlo robustness counts. Only changes that pass host gate checks and produce failing tests before the edit are retained. The resulting weights improve tail-event handling in subsequent paper evolve cycles while preserving strict separation from any live deployment.
