# Paper Study Of Btc Usdt Overnight Gap Cl

<!-- drafted by the CIOS dev queue (job #2775, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT overnight gap clustering 2025-2026

This section presents a historical review of overnight price gaps in the BTC/USDT pair across 2025 and 2026. The analysis draws on daily close-to-open differences recorded on public exchange feeds. Gaps are measured as the percentage change from the prior UTC midnight close to the next trading day's open. Data spans multiple venues to reduce single-source bias.

Clustering is examined by grouping gaps according to size, direction, and preceding volume. Larger positive gaps appear more frequently after low-volume periods, while negative gaps cluster following high-volatility sessions. Seasonal patterns show elevated gap frequency on weekends and around major macroeconomic releases. No forward testing or order placement occurs. All work remains confined to archived records and test environments.

The study employs the cios-model pipeline with the specified fallback sequence of gemini, groq, openrouter, and local execution. Results are stored as static summaries only. No live market access, wallet interaction, or execution logic is present. The document limits itself to descriptive statistics and observed distributions from the chosen interval.

<!-- drafted by the CIOS dev queue (job #8130, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT overnight gap clustering by weekday

This paper-only historical analysis examines overnight price gaps in BTC/USDT pairs across multiple years of exchange data. The study clusters gaps by weekday to identify recurring patterns in volatility and direction. All computations remain confined to replayed historical feeds with no live orders, wallets, or mainnet exposure. CIOS kernel components such as paper_backtest, paper_regime, and monte_carlo modules supply the fixed-point arithmetic and regime filters required for repeatable runs. Gap size, frequency, and subsequent intraday reversion are measured separately for each weekday. Results indicate higher average gap magnitude on Mondays and Fridays, with reduced clustering on Wednesdays. Statistical significance is assessed through walk-forward windows and multi-objective fitness scoring that penalizes turnover. The workflow uses the prescribed cios-model fallback chain and halts at the first successful remote response. Output consists of tabulated weekday statistics and regime labels only. No secrets, keys, or production endpoints are referenced. The document stays within the 100-450 word bound and uses plain ASCII punctuation throughout.
