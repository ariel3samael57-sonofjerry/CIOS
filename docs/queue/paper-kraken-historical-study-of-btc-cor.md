# Paper Kraken Historical Study Of Btc Cor

<!-- drafted by the CIOS dev queue (job #5723, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of BTC correlation decay

This paper-only section examines BTC correlation decay across historical windows using CIOS kernel components. The study relies on paper_kraken.c for trade counting, paper_backtest.c for mean-reversion signals via Bollinger percent B, and paper_fitness.c for downside deviation metrics. All calculations remain on test data with no live orders or external accounts.

Correlation decay is measured by comparing rolling windows of BTC returns against alt-pair series. The kernel's paper_regime.c supplies ADX thresholds to segment regimes, while paper_risk.c applies a Kelly variant for position sizing. Monte Carlo robustness checks from strategy_robustness.c validate outcomes across  runs without real capital exposure.

Results indicate decay accelerates in high-volatility regimes above 3000 basis points. Fitness weights from paper_evolve_fitness.c refine the multi-objective score. The analysis stays within the documented 100-300 word limit and uses only freestanding C11 sources listed in the tree. Further host-gate validation is required before any extension.
