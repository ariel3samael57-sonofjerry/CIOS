# Paper Kraken Study 2024 2025 Correlation

<!-- drafted by the CIOS dev queue (job #5557, model tier large); merged on green CI, reported -->
## Paper Kraken: Study 2024-2025 correlation decay on major pairs

This paper-only historical analysis examines correlation decay across major trading pairs from 2024 through 2025. All work stays within testnet and simulated environments using CIOS kernel components. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The study draws on paper_kraken.c, paper_backtest.c, paper_fitness.c, paper_risk.c, and related modules in kernel/. These files supply the simulation framework for mean-reversion tests, risk budgeting, and fitness scoring. Data ingestion routes through colab_ingest.c and journal.c to maintain traceable logs without external dependencies.

Analysis proceeds via cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. Each run records outcomes in paper_regime.c and walkforward.c to isolate regime shifts and decay patterns. Results feed into pareto_refine.c for multi-objective weight adjustment under strict paper constraints.

Host-gate verification and test passage remain mandatory before any further expansion. The approach favors measured remote paths over local shortcuts to reduce repeated failures. Output stays limited to factual observations of simulated correlation trends.
