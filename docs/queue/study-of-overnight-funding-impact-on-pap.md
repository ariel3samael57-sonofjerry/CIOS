# Study Of Overnight Funding Impact On Pap

<!-- drafted by the CIOS dev queue (job #12879, model tier large); merged on green CI, reported -->
## Study of overnight funding impact on paper mean-reversion

Historical simulation analysis in CIOS 0.99.0 examines overnight funding costs within paper mean-reversion strategies. The kernel supports this through paper_backtest, paper_risk, paper_slope_filter, and synth_mean_reversion modules that run entirely on test data. All calculations stay inside the freestanding C11 environment with no external network calls or live positions.

Overnight funding is modeled by adjusting equity curves after each session close using fixed basis-point rates drawn from historical ranges. The walkforward and batch_walkforward routines expand training windows while applying these adjustments to measure net returns. Regime filters from paper_regime and adx_slope_threshold_walker reduce exposure during high-volatility periods that amplify funding drag.

Paper_drawdown and paper_mae functions track peak-to-trough effects that compound when funding is subtracted daily. Monte-carlo stubs in cios_monte_carlo and paper_kraken_backtest generate outcome distributions under varied funding assumptions. All paths remain testnet or paper only.

The study produces numeric fitness scores that feed evolve and fitness modules for strategy refinement. Output consists of equity series, drawdown statistics, and session-level funding totals. No real wallets, keys, or mainnet activity occur at any stage.
