# Paper Krakenbot Study Of Intraday Volati

<!-- drafted by the CIOS dev queue (job #16201, model tier large); merged on green CI, reported -->
## Paper krakenbot: Study of intraday volatility clustering patterns

Paper krakenbot performs historical analysis of intraday volatility clustering on recorded price series. The work stays within paper and testnet bounds with no mainnet activity, live orders, wallets, or keys. Kernel sources supply the required logic through paper_kraken.c for multi-timeframe backtests, paper_kraken_backtest.c for session filters, paper_slope_filter.c for trend checks, and paper_drawdown.c for risk limits. These modules feed into paper_fitness.c and fitness_drawdown.c to score regime persistence without external data feeds.

Analysis proceeds by loading fixed historical returns into walkforward routines that isolate volatility clusters across London and New York sessions. Regime detection relies on adx_slope_threshold_walker and hurst_rs calculations already present in the tree. Output remains confined to console logs and journal entries for later review. All steps execute under the t3.micro guard and require green CI before any merge. The resulting study produces repeatable metrics on cluster duration and transition frequency drawn solely from the listed paper modules.
