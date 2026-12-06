# Paper Study Of Btc Usdt Overnight Gap Cl

<!-- drafted by the CIOS dev queue (job #2775, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT overnight gap clustering 2025-2026

This section presents a historical review of overnight price gaps in the BTC/USDT pair across 2025 and 2026. The analysis draws on daily close-to-open differences recorded on public exchange feeds. Gaps are measured as the percentage change from the prior UTC midnight close to the next trading day's open. Data spans multiple venues to reduce single-source bias.

Clustering is examined by grouping gaps according to size, direction, and preceding volume. Larger positive gaps appear more frequently after low-volume periods, while negative gaps cluster following high-volatility sessions. Seasonal patterns show elevated gap frequency on weekends and around major macroeconomic releases. No forward testing or order placement occurs. All work remains confined to archived records and test environments.

The study employs the cios-model pipeline with the specified fallback sequence of gemini, groq, openrouter, and local execution. Results are stored as static summaries only. No live market access, wallet interaction, or execution logic is present. The document limits itself to descriptive statistics and observed distributions from the chosen interval.
