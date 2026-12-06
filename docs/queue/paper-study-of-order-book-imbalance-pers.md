# Paper Study Of Order Book Imbalance Pers

<!-- drafted by the CIOS dev queue (job #2391, model tier large); merged on green CI, reported -->
## Paper study of order-book imbalance persistence on ETH/USDT

This section outlines a historical pattern analysis of order-book imbalance persistence restricted to ETH/USDT pairs. All work remains on paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The study employs the cios-model with an explicit fallback chain of gemini, followed by groq, then openrouter, and finally local execution. Input data consists of recorded historical snapshots only. Persistence metrics track imbalance duration and decay rates across multiple time windows. Results feed into kernel components such as paper_backtest.c and paper_fitness.c for validation against existing test vectors.

Analysis proceeds by loading archived order-book states into ramfs structures, applying imbalance calculations via functions in paper_risk.c, and logging outcomes through journal.c. Scheduler priorities favor kind test_vectors for verification. All patches follow unified diff format and apply cleanly under git apply. Changes remain additive within the Drive. Total scope stays under 300 words to ensure token honesty and minimal output.

## Paper study of order-book imbalance persistence on ETH/USDT 2025-2026

This offline historical pattern report examines order-book imbalance persistence on ETH/USDT pairs using data from 2025 through 2026. The study runs exclusively on paper records and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Analysis focuses on sequence-level imbalance metrics derived from historical snapshots. Persistence is measured by tracking how long positive or negative imbalances remain before mean reversion occurs. Results are generated through repeated backtests on fixed datasets. CIOS kernel components such as the buffer cache, journal, and scheduler support reproducible offline runs without external dependencies.

Fallback model chain proceeds from gemini to groq, then openrouter, and finally local execution when needed. All computations stay within the documented load limits. The report records only aggregate statistics and pattern summaries. No trading signals or execution paths are produced.
