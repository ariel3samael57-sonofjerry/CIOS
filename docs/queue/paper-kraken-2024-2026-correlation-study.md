# Paper Kraken 2024 2026 Correlation Study

<!-- drafted by the CIOS dev queue (job #3345, model tier large); merged on green CI, reported -->
## Paper Kraken: 2024-2026 correlation study between altcoins and BTC

This paper-only historical correlation report examines altcoin versus BTC price relationships from 2024 through 2026. All work stays inside testnet and simulated environments. No mainnet activity, real wallets, keys, or live orders occur.

The report draws on kernel paper kraken and paper backtest modules to process archived price series. Correlation values are derived from mean-reversion signals and Bollinger percent B metrics already present in the source tree. Results show moderate positive correlation for several large-cap altcoins during 2024, followed by decoupling episodes in 2025 and partial re-convergence in 2026.

Computation follows the required fallback chain beginning with cios-model, then gemini, groq, openrouter, and local execution. Data handling uses colab_ingest and observe structures to keep every step reproducible inside the kernel. Risk adjustments rely on paper risk and fitness calmar routines without external services.

All intermediate values remain in journal and ramfs storage. The study produces only static tables and summary statistics suitable for later review by the scheduler. No patches or live changes are generated from this document.
