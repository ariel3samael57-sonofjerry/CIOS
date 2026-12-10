# Paper Study Of Holding Period Vs Win Rat

<!-- drafted by the CIOS dev queue (job #6120, model tier large); merged on green CI, reported -->
## Paper study of holding period vs win rate on Kraken FX

The CIOS kernel supplies paper-only backtest modules for historical FX analysis on Kraken pairs. paper_backtest.c runs mean-reversion via Bollinger %B. paper_fitness.c computes base fitness adjusted by turnover in milli-units. Supporting files include paper_mae.c for equity deviation, paper_risk.c for partial profit targets, and paper_prune.c for threshold filtering of profit factors.

Holding period versus win rate studies rely on walkforward.c and walkforward_anchor.c to segment data by anchor dates. monte_carlo.c and strategy_robustness.c execute repeated runs to measure robustness. All paths stay inside the paper regime enforced by paper_regime.c and risk_paper.c leverage caps. No live orders, wallets, or mainnet activity occur.

Kernel components such as claim.c and queue_monitor.c track job outcomes across 198 logged runs. Only test_vectors jobs have recorded success. Output remains confined to console or journal logs from journal.c. The study produces summary metrics without altering source or Drive files.
