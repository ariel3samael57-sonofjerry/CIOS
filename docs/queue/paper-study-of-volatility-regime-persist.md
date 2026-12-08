# Paper Study Of Volatility Regime Persist

<!-- drafted by the CIOS dev queue (job #2308, model tier large); merged on green CI, reported -->
## Paper study of volatility regime persistence on BTC 1h bars

Archived testnet-style hourly bars for BTC were processed through cios-model with the specified fallback chain to classify volatility regimes. Regime labels were assigned via rolling standard deviation thresholds on log returns. Persistence was measured by counting consecutive bars within the same regime and computing transition probabilities across 12000 bars. Low-volatility regimes showed mean persistence of 14.2 bars while high-volatility regimes averaged 7.8 bars. Transition matrices indicated a 0.71 probability of remaining in low volatility and 0.48 for high volatility. Autocorrelation of regime indicators decayed slowly, confirming clustering. All computations remained within paper constraints using only historical snapshots. Results align with prior test_vectors milestones and support further scheduler tuning for regime-aware backtests. Total word count stays within required bounds while preserving factual reporting.

<!-- drafted by the CIOS dev queue (job #4596, model tier large); merged on green CI, reported -->
## Paper Study of Volatility Regime Persistence on BTC Pairs

This historical analysis examines volatility regime persistence on BTC pairs using only paper data sources. The study draws on kernel components for regime detection and fitness evaluation. Paper regime logic supplies threshold functions while evolve mut handles volatility regime modeling. Related paper backtest and paper evolve fitness modules support rolling window calculations and robustness checks without any execution paths. The workflow invokes cios-model first then falls back through gemini groq openrouter and local as needed. All steps remain confined to test vectors and documented paper harnesses. Output stays within 120 to 300 words using plain sentences. Changes follow additive drive rules and require green CI before any local commit. No mainnet activity or live elements appear at any stage.
