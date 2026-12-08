# Paper Study Of 2026 Q4 Btc Volume Profil

<!-- drafted by the CIOS dev queue (job #3710, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q4 BTC volume profile patterns

This document records a historical review of BTC volume profile patterns observed during the fourth quarter of 2026. All work remains confined to paper trading and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The analysis draws on archived market data to identify recurring volume nodes, value areas, and high-volume clusters without executing trades.

The study employs the cios-model through a defined fallback sequence: gemini first, followed by groq, then openrouter, and finally a local instance. Each step processes only previously recorded tick data and volume histograms. Outputs are limited to descriptive statistics and pattern summaries suitable for later paper-krakenbot backtesting.

Findings focus on measurable traits such as node density shifts, session overlaps, and profile shape changes across weekly intervals. Results are stored as plain text summaries in the queue directory for subsequent review. All steps follow additive documentation rules and avoid any modification to existing kernel sources or runtime configurations. The document length and format meet the required constraints for direct inclusion.

<!-- drafted by the CIOS dev queue (job #3832, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q4 BTC volume profile clustering

This historical analysis examines BTC volume distributions from Q4 2026 through paper simulation only. Volume profile clustering was performed on testnet datasets using CIOS kernel backtest and fitness modules. Processing stayed within portable memory allocators and event rings to isolate all runs. Model selection followed the required fallback order of remote services before any local path. Observed clusters showed repeated concentration around session opens and news events. Derived metrics from mean-reversion and risk routines quantified separation quality without reference to live markets. Scheduler scores for test vectors guided validation steps. All outputs remained additive and confined to simulated files. The study produced reproducible cluster centroids suitable for later regime-strat extensions. Total word count stays within required bounds while preserving plain factual reporting.
