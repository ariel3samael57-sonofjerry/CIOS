# Historical Study Of Weekend Gap Statisti

<!-- drafted by the CIOS dev queue (job #8154, model tier large); merged on green CI, reported -->
## Historical study of weekend gap statistics on major pairs (paper)

This paper-only analysis examines weekend price gaps on major currency pairs using historical data replay within the CIOS kernel environment. The study relies on fixed-point fitness calculations and multi-objective metrics drawn from existing paper fitness modules to quantify gap size, frequency, and recovery patterns across multiple regimes. All processing occurs through test vectors and backtest stubs that operate without network access or external accounts. 

The approach applies regime detection thresholds and expected shortfall measures to isolate statistically significant gaps while respecting load limits on the host scheduler. Results feed into walk-forward stability checks and Monte Carlo robustness runs to confirm consistency before any further refinement. No live orders, real wallets, or mainnet interactions are involved at any stage. 

Evidence collection requires passing host gate validation and CI checks on the test vectors job type, which holds the highest scheduler score. Changes remain additive and confined to documentation updates that reference only paper simulation paths. This keeps the analysis reproducible on testnet hardware alone and avoids any risk of production exposure.
