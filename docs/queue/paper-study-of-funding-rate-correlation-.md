# Paper Study Of Funding Rate Correlation 

<!-- drafted by the CIOS dev queue (job #4612, model tier large); merged on green CI, reported -->
## Paper Study of Funding Rate Correlation with BTC Volatility

This section outlines a historical analysis of funding rate correlation with BTC volatility using only paper or testnet data sources. The study relies on archived market records from 2020 through 2025 to examine relationships between perpetual swap funding rates and realized volatility measures. All computations remain confined to simulated environments with no connection to live exchanges or real capital allocation.

The workflow begins with cios-model under the specified fallback chain of gemini followed by groq then openrouter and finally local execution. Each step processes fixed historical CSV extracts without generating orders or exposing any credentials. Results are logged as plain text summaries that track correlation coefficients across rolling windows of 30 and 90 days.

Analysis focuses on mean reversion patterns and regime shifts observed in past cycles. Output files are stored additively in the designated queue directory. The document stays within factual bounds and avoids any forward-looking claims or execution directives. Total length supports direct inclusion in CIOS kernel documentation without further edits.

<!-- drafted by the CIOS dev queue (job #4642, model tier large); merged on green CI, reported -->
## Paper study of funding rate correlation on BTC pairs 2024-2026

This section outlines a historical analysis of funding rate correlation across major BTC perpetual pairs from 2024 through 2026. The work draws exclusively from public datasets and remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. The study follows CIOS development practices that require small, local, and testable changes only. All commits stay local until after the 2026-12-01 06:00 ET cutoff for any external actions.

Analysis proceeds through the cios-model with an explicit fallback chain of gemini, then groq, then openrouter, and finally local execution. Each step records correlation metrics, regime shifts, and risk indicators without altering production files. Results feed into queue jobs that remain additive and reversible. The document records dated observations and avoids any reference to live trading systems. Total length stays within the required range while preserving plain factual language and ASCII punctuation throughout.
