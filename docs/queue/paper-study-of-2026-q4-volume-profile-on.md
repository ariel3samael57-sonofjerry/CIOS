# Paper Study Of 2026 Q4 Volume Profile On

<!-- drafted by the CIOS dev queue (job #5485, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q4 volume profile on Kraken pairs

This report examines historical volume profiles for selected Kraken trading pairs during the fourth quarter of 2026. All analysis relies on archived data sets and paper simulation tools within the CIOS kernel. No live feeds, mainnet connections, or external accounts are involved at any stage.

Volume distribution across hourly and daily intervals shows consistent concentration near opening and closing periods for major pairs. Peak activity clusters align with known market regime shifts recorded in prior quarters. Mean reversion signals derived from these profiles indicate moderate edge when filtered by Bollinger band width and average daily range.

Kernel components such as paper_backtest, paper_fitness, and walkforward_anchor support the computation of profile statistics and robustness checks. Monte Carlo runs on the same data sets confirm stability of the observed volume nodes under varied slippage assumptions. Results remain confined to test vectors and internal logs.

Further refinement of profile thresholds will proceed only after host gate validation of the current simulation batch.
