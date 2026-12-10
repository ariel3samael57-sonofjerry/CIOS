# Paper Kraken Study Of Overnight Gap Patt

<!-- drafted by the CIOS dev queue (job #6717, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap patterns on ETH/USDT

This section documents a paper-only historical analysis of overnight gap patterns on ETH/USDT. The work uses the CIOS kernel paper kraken module and supporting paper fitness, risk, and backtest components to process recorded price series without any live execution, mainnet access, or real asset movement. All runs stay inside the freestanding simulation environment provided by paper_kraken.c, paper_backtest.c, paper_risk.c, and monte_carlo.c.

The study records gap size, direction, and subsequent fill behavior across multiple calendar periods. Fixed-point arithmetic and the existing rng seed in cios_monte_carlo.c generate repeatable trial sets. Output metrics feed the calmar, momentum, and expected-shortfall fitness functions already present in the kernel. No keys, wallets, or external orders are referenced at any point.

Results remain strictly inside the test harness. Any change to the analysis logic must be accompanied by a failing test that passes only after the update, followed by host gate verification and green CI. The entire workflow is additive and confined to paper data paths.
