# Generate 2026 Q4 Btc Funding Rate Correl

<!-- drafted by the CIOS dev queue (job #2723, model tier large); merged on green CI, reported -->
## Generate 2026-Q4 BTC funding-rate correlation study for paper krakenbot

This paper-only historical analysis examines BTC funding-rate correlations across selected alt pairs for the fourth quarter of 2026. All work remains confined to test data and backtest logs. No live orders, mainnet access, or real wallets are involved at any stage.

The study begins by loading archived funding-rate series and price vectors into the kernel journal subsystem. A cios-model instance processes the dataset with an explicit fallback chain: gemini first, followed by groq, then openrouter, and finally a local model if prior endpoints return errors. Correlation thresholds are computed once per pair using the existing paper_risk and paper_fitness modules.

Results are written to a new Drive entry under the queue directory. The report records mean-reversion signals, maximum drawdown figures, and Calmar-weighted scores for each pair. Only additive file operations are permitted. The final document stays within 300 words, uses plain ASCII punctuation, and contains no code fences or executable fragments. Mid-tier remote inference is retained to avoid local-only shortcuts observed in prior junk outputs.
