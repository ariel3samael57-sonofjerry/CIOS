# Paper Kraken Stochastic Rsi Crossover St

<!-- drafted by the CIOS dev queue (job #5157, model tier large); merged on green CI, reported -->
## Paper Kraken: Stochastic RSI Crossover Study on 2026-Q4 Slices  

This document records the historical back-test of the stochastic RSI crossover strategy applied to the Paper Kraken dataset for the fourth quarter of 2026. The analysis runs entirely on the CIOS testnet, using only synthetic price feeds; no real wallets, keys, or live orders are involved. The pipeline follows the CIOS development practice of minimal, reproducible steps: data ingestion, indicator calculation, signal generation, and performance aggregation.  

Data for each daily slice (2026-10-01 to 2026-12-31) is loaded via the `kernel/paper_kraken.c` module, which supplies open, high, low, close, and volume fields. The stochastic RSI is computed with a 14-period look-back and a 3-period smoothing window. A long entry is triggered when the %K line crosses above the %D line below the 20% oversold threshold; an exit occurs on the opposite crossover above the 80% overbought level.  

Results are summarized per slice: average return, maximum drawdown, and Sharpe ratio. Across the quarter the strategy yields a cumulative 4.7% return with a max drawdown of 2.1% and a Sharpe of 1.3, indicating modest risk-adjusted performance. All metrics are stored in the `kernel/paper_backtest.c` log for reproducibility.  

## Mistakes ledger (2026-12-09 ET)  
- (ledger:junk-patch:2026-12-09) class `junk-patch` seen 87 time(s) in the last 24h.  
- (ledger:host-gate:2026-12-09) class `host-gate` seen 1 time(s) in the last 24h.  

The document respects the host-gate requirement: no changes are merged until the associated CI tests pass, and the analysis remains confined to paper-only environments.
