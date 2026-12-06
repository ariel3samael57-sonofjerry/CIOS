# Paper Study Of Order Book Imbalance Pers

<!-- drafted by the CIOS dev queue (job #2604, model tier large); merged on green CI, reported -->
## Paper study of order-book imbalance persistence on ETH/USDT 2025-2026

This offline historical pattern report examines order-book imbalance persistence on ETH/USDT pairs using data from 2025 through 2026. The study runs exclusively on paper records and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Analysis focuses on sequence-level imbalance metrics derived from historical snapshots. Persistence is measured by tracking how long positive or negative imbalances remain before mean reversion occurs. Results are generated through repeated backtests on fixed datasets. CIOS kernel components such as the buffer cache, journal, and scheduler support reproducible offline runs without external dependencies.

Fallback model chain proceeds from gemini to groq, then openrouter, and finally local execution when needed. All computations stay within the documented load limits. The report records only aggregate statistics and pattern summaries. No trading signals or execution paths are produced.
