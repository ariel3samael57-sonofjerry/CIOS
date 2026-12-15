# Paper Kraken Historical Study Of Btc Fun

<!-- drafted by the CIOS dev queue (job #12204, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of BTC funding-rate regimes 2025-2026

This section documents a paper-only analysis of BTC funding-rate regimes derived from on-chain signals between 2025 and 2026. All work uses the CIOS kernel modules in kernel/paper_kraken.c and kernel/paper_kraken_backtest.c. The study applies walk_forward_stability to parameter windows and filter_session_hourly to isolate session effects. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The analysis runs exclusively on testnet or historical replay data. Components such as paper_risk_check_corr and paper_drawdown_check enforce position limits and equity checks before any regime classification. Output remains confined to journal logs via cios_journal_log and console writes. Kernel files including kernel/paper_regime.c and kernel/paper_fitness.c supply the supporting metrics for regime slope and sortino evaluation.

Results feed into evolve.c fitness calculations under fixed-point arithmetic. All steps respect the t3.micro load guard and require green CI before any merge. The document records only testnet-verified observations and avoids any executable scaffolding.
