# Paper Study Of Order Book Imbalance Sign

<!-- drafted by the CIOS dev queue (job #5601, model tier large); merged on green CI, reported -->
## Paper study of order-book imbalance signals on BTC 2024-2026

This section outlines a historical analysis of order-book imbalance signals on BTC using only paper or testnet data from 2024 through 2026. The study runs exclusively through cios-model with the fallback chain gemini then groq then openrouter then local. All processing stays within kernel components such as paper_backtest.c, paper_fitness.c, paper_risk.c and walkforward.c. No mainnet activity, real wallets, keys or live orders occur at any stage.

The workflow begins with data ingestion via colab_ingest.c and journal.c for logging. Imbalance metrics feed into monte_carlo.c and fitness_calmar.c for robustness checks. Results route through claim.c and queue_monitor.c before final review by supply_verify.c. Every step requires host gate approval and test passage. Changes remain additive only. The analysis produces plain text reports under 300 words that document signal performance without code or secrets. Mid-remote model paths receive priority when prior outputs fail quality gates.
