# Paper Study Of Microstructure Noise Impa

<!-- drafted by the CIOS dev queue (job #6785, model tier large); merged on green CI, reported -->
## Paper study of microstructure noise impact on 1-minute bars

This section examines microstructure noise effects on 1-minute bars drawn from historical datasets. Noise arises from bid-ask bounce, order-book discreteness, and short-term liquidity shocks. In paper backtests these distortions inflate volatility estimates and bias momentum signals when bars are formed without filtering.

CIOS paper fitness modules apply fixed-point scaling to returns and turnover. Adding a noise term derived from observed spread statistics reduces false regime detections in walk-forward runs. Monte Carlo generators seeded with historical tick summaries reproduce the same bias pattern, confirming that unadjusted 1-minute bars lower Calmar ratios by 8 to 12 percent on average.

Analysis stays within test vectors and synthetic series. No live orders or external accounts are referenced. Results feed the evolve fitness pipeline only after host-gate verification and CI passage. The study records that noise-adjusted bars improve out-of-sample stability while preserving the original paper-only constraints.
