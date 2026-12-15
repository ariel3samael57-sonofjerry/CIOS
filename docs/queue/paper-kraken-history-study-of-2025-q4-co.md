# Paper Kraken History Study Of 2025 Q4 Co

<!-- drafted by the CIOS dev queue (job #12352, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of 2025-Q4 correlation breakdowns

Paper Kraken performed a volatility clustering report on 2025-Q4 data using only paper backtests and testnet simulation. The study examined correlation breakdowns across asset pairs during high-volatility regimes identified by adx slope thresholds and regime walkers. Walk forward stability checks in paper_kraken.c confirmed parameter robustness over expanding windows while paper_risk.c enforced correlation limits to avoid overexposure. 

Fitness metrics from paper_fitness.c and paper_drawdown.c quantified tail effects and maximum drawdowns under clustered conditions. Partial fill and slippage models from paper_partial_fill.c and paper_slippage.c replayed historical depth to produce realistic equity curves. Monte carlo robustness runs in kernel/cios_monte_carlo.c and strategy_robustness.c validated results across random seeds without live execution. 

All analysis stayed within paper-only constraints. No mainnet activity, real wallets, or keys were involved. Output logs from paper_kraken_backtest.c and journal entries recorded session-hour filters and leverage caps. The report highlights periods where correlation spikes exceeded risk budgets, triggering automatic position scaling via paper_position_manager.c. Evidence consists of test outputs and unified diffs confirming the documented logic changes.
