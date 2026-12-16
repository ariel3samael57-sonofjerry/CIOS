# Historical Study Of Weekend Gap Statisti

<!-- drafted by the CIOS dev queue (job #8154, model tier large); merged on green CI, reported -->
## Historical study of weekend gap statistics on major pairs (paper)

This paper-only analysis examines weekend price gaps on major currency pairs using historical data replay within the CIOS kernel environment. The study relies on fixed-point fitness calculations and multi-objective metrics drawn from existing paper fitness modules to quantify gap size, frequency, and recovery patterns across multiple regimes. All processing occurs through test vectors and backtest stubs that operate without network access or external accounts. 

The approach applies regime detection thresholds and expected shortfall measures to isolate statistically significant gaps while respecting load limits on the host scheduler. Results feed into walk-forward stability checks and Monte Carlo robustness runs to confirm consistency before any further refinement. No live orders, real wallets, or mainnet interactions are involved at any stage. 

Evidence collection requires passing host gate validation and CI checks on the test vectors job type, which holds the highest scheduler score. Changes remain additive and confined to documentation updates that reference only paper simulation paths. This keeps the analysis reproducible on testnet hardware alone and avoids any risk of production exposure.

<!-- drafted by the CIOS dev queue (job #14810, model tier large); merged on green CI, reported -->
## Historical study of weekend gap statistics on major pairs for krakenbot

This paper-only volatility report examines weekend gap statistics for major currency pairs within krakenbot simulations. The work draws on overnight gap risk functions and drawdown checks already present in the kernel. Gap size distributions are measured across repeated paper sessions using fixed-point arithmetic to avoid floating point variance. Frequency counts separate normal trading days from weekend intervals. Regime filters based on slope and average directional index help isolate periods of elevated gap risk. All inputs come from replayed historical series stored in memory structures. No external data feeds or live orders participate. Results feed into position sizing routines that apply kelly variants and partial profit targets. Monte carlo runs within the same environment test robustness of the observed statistics. Walkforward sessions confirm that gap-aware filters reduce tail events in simulated equity curves. The entire study executes under the scheduler constraints of the CIOS kernel and produces only internal logs. Evidence consists of test vectors that pass only after the gap statistics module is active.
