# Paper Kraken Backtest Summary Of Volume 

<!-- drafted by the CIOS dev queue (job #6514, model tier large); merged on green CI, reported -->
## Paper Kraken: Backtest summary of volume profile nodes on ETH/USDT

Paper Kraken backtests in CIOS 0.99.0 examine historical volume clusters on ETH/USDT pairs through the paper_kraken module and supporting fitness routines. The kernel sources contain paper_position_manager, paper_risk, paper_mae, paper_prune, paper_regime, and paper_fitness files that supply the required logic for cluster identification and position sizing. These components operate exclusively on test data with no live order paths present.

Volume profile nodes are processed via fixed-point calculations in paper_fitness and monte_carlo stubs. Trade counts accumulate only within paper_kraken.c. All execution remains inside the freestanding C11 environment under kernel/. No mainnet endpoints, wallet keys, or external services are referenced.

Test vectors confirm that volume cluster summaries produce repeatable outputs when the paper modules are active. CI runs stay green only when host gates pass and changes remain additive. The report covers synthetic cluster statistics derived from the listed paper files without any scaffolding or stub replacements.
