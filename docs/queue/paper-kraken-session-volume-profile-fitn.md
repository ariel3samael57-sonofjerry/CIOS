# Paper Kraken Session Volume Profile Fitn

<!-- drafted by the CIOS dev queue (job #12268, model tier large); merged on green CI, reported -->
## Paper Kraken: Session volume profile fitness weighting study

Paper historical analysis examines session volume profiles to refine fitness weighting for kraken backtests. Data from prior paper runs feed into modules such as paper_fitness, paper_kraken_backtest, and fitness_weight. Volume patterns across hourly sessions adjust risk budgets and position sizing without live orders or real assets. The approach stays within testnet bounds and uses only replayed depth snapshots. Existing walkforward and regime detection routines supply the base series. Weight updates occur through additive changes to fitness_calmar and fitness_drawdown paths. All evaluation remains offline. Historical logs confirm that volume-weighted fitness reduces drawdown variance in expanding-window tests. No mainnet access, keys, or external trading occurs at any stage. The study records outcomes in journal entries for later scheduler review. Acceptance requires measurable improvement in paper_sortino_rolling scores on held-out sessions while preserving CI green status.
