# Paper Study Of Krakenbot Performance Acr

<!-- drafted by the CIOS dev queue (job #5136, model tier large); merged on green CI, reported -->
## Paper study of krakenbot performance across different market regimes

Historical regime labeling analysis forms the core of this paper study on krakenbot performance. The work examines krakenbot behavior across labeled market regimes using only paper and testnet data. Regime detection draws from paper_regime.c and paper_backtest.c to classify periods by volatility and trend metrics. Performance metrics include downside deviation, Calmar ratios, and partial profit targets tracked in paper_risk.c and paper_fitness.c.

Krakenbot instances run under controlled paper conditions with no live orders or external accounts. Regime-specific results show varying trade counts and risk-adjusted returns when mean-reversion signals from synth_mean_reversion.c interact with different ADX thresholds. Monte Carlo robustness checks from monte_carlo.c and strategy_robustness.c validate outcomes across repeated runs. All evaluations stay within the documented paper-only constraints and use cios-model with the specified fallback chain for analysis steps.

The study records outcomes in paper_kraken.c and related modules to support later refinement of regime-aware allocation. Results remain reproducible on testnet hardware without mainnet exposure.
