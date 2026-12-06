# Paper Study Of 2026 Q4 Btc Funding Rate 

<!-- drafted by the CIOS dev queue (job #2598, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q4 BTC funding-rate regime shifts on intraday returns

This study examines historical regime shifts in Bitcoin funding rates during the fourth quarter of 2026 and their measured effects on intraday returns. Work uses only archived test data sets. All processing stays inside paper and testnet boundaries with no mainnet access or live positions. The cios-model handles data ingestion and statistical detection through the ordered fallback chain of gemini, groq, openrouter, and local execution. Regime boundaries are located via volatility thresholds applied to funding-rate series. Intraday return series are then aligned to those boundaries to quantify mean shifts and correlation changes across fixed windows. Output consists of dated shift logs and summary tables stored as additive files. No secrets, keys, or external accounts are referenced. The resulting document records observed patterns for later review under CIOS test-vector scoring.
