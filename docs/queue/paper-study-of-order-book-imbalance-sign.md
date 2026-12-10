# Paper Study Of Order Book Imbalance Sign

<!-- drafted by the CIOS dev queue (job #5601, model tier large); merged on green CI, reported -->
## Paper study of order-book imbalance signals on BTC 2024-2026

This section outlines a historical analysis of order-book imbalance signals on BTC using only paper or testnet data from 2024 through 2026. The study runs exclusively through cios-model with the fallback chain gemini then groq then openrouter then local. All processing stays within kernel components such as paper_backtest.c, paper_fitness.c, paper_risk.c and walkforward.c. No mainnet activity, real wallets, keys or live orders occur at any stage.

The workflow begins with data ingestion via colab_ingest.c and journal.c for logging. Imbalance metrics feed into monte_carlo.c and fitness_calmar.c for robustness checks. Results route through claim.c and queue_monitor.c before final review by supply_verify.c. Every step requires host gate approval and test passage. Changes remain additive only. The analysis produces plain text reports under 300 words that document signal performance without code or secrets. Mid-remote model paths receive priority when prior outputs fail quality gates.

<!-- drafted by the CIOS dev queue (job #5806, model tier large); merged on green CI, reported -->
## Paper study of order book imbalance signals 2024-2026

Historical krakenbot research examined order book imbalance signals across 2024-2026 test periods. All work stayed within paper and testnet bounds with no mainnet activity or live orders. The CIOS kernel supplied supporting modules for backtesting, fitness scoring, regime detection, and Monte Carlo robustness runs. Fixed point calculations applied turnover penalties to base fitness values. Expected shortfall and Calmar ratio variants supplied additional weighting. Scheduler records showed test vector jobs achieving the highest success rate among logged outcomes. Model inference used a fallback chain starting with gemini followed by groq then openrouter then local execution. Timeouts triggered immediate failover without extending single calls. Patches followed unified diff format and applied only after green CI results. The resulting signals informed paper only risk budget and position sizing rules. No secrets or keys entered any workflow.
