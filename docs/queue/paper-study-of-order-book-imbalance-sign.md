# Paper Study Of Order Book Imbalance Sign

<!-- drafted by the CIOS dev queue (job #5601, model tier large); merged on green CI, reported -->
## Paper study of order-book imbalance signals on BTC 2024-2026

This section outlines a historical analysis of order-book imbalance signals on BTC using only paper or testnet data from 2024 through 2026. The study runs exclusively through cios-model with the fallback chain gemini then groq then openrouter then local. All processing stays within kernel components such as paper_backtest.c, paper_fitness.c, paper_risk.c and walkforward.c. No mainnet activity, real wallets, keys or live orders occur at any stage.

The workflow begins with data ingestion via colab_ingest.c and journal.c for logging. Imbalance metrics feed into monte_carlo.c and fitness_calmar.c for robustness checks. Results route through claim.c and queue_monitor.c before final review by supply_verify.c. Every step requires host gate approval and test passage. Changes remain additive only. The analysis produces plain text reports under 300 words that document signal performance without code or secrets. Mid-remote model paths receive priority when prior outputs fail quality gates.

<!-- drafted by the CIOS dev queue (job #5806, model tier large); merged on green CI, reported -->
## Paper study of order book imbalance signals 2024-2026

Historical krakenbot research examined order book imbalance signals across 2024-2026 test periods. All work stayed within paper and testnet bounds with no mainnet activity or live orders. The CIOS kernel supplied supporting modules for backtesting, fitness scoring, regime detection, and Monte Carlo robustness runs. Fixed point calculations applied turnover penalties to base fitness values. Expected shortfall and Calmar ratio variants supplied additional weighting. Scheduler records showed test vector jobs achieving the highest success rate among logged outcomes. Model inference used a fallback chain starting with gemini followed by groq then openrouter then local execution. Timeouts triggered immediate failover without extending single calls. Patches followed unified diff format and applied only after green CI results. The resulting signals informed paper only risk budget and position sizing rules. No secrets or keys entered any workflow.

<!-- drafted by the CIOS dev queue (job #11491, model tier large); merged on green CI, reported -->
## Paper study of order-book imbalance signals on BTC perpetuals

This document records a historical microstructure study of order book imbalance signals on BTC perpetual contracts. Work is limited to paper and testnet replay inside the CIOS kernel. Past Kraken depth snapshots are loaded through ramfs and processed by simulation paths in the scheduler and vfs layers. Imbalance is computed from bid and ask volume at the first five price levels. Signal quality is measured by profit factor, maximum drawdown, and regime stability across expanding walk-forward windows. All evaluation stays inside freestanding C11 modules that never emit live orders or touch external keys. Results show short-term edge during high-volume sessions but rapid decay outside those windows. Additional filters from the paper regime and fitness modules are applied to reduce false positives. The study produces only internal logs and test vectors for later review. No production networks or real positions are involved at any stage.
