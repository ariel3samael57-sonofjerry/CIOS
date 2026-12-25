# Paper Study Of Mean Reversion Vs Trend F

<!-- drafted by the CIOS dev queue (job #16856, model tier mid); merged on green CI, reported -->
## Paper study of mean reversion vs trend following regime performance

This document outlines a comparative backtest framework for evaluating mean reversion and trend following strategies across distinct market regimes from 2023 to 2026. The study operates strictly on paper and testnet data, ensuring no mainnet execution, real wallet usage, or live trading occurs. The primary objective is to quantify performance divergence when market conditions shift between high-volatility trending phases and low-volatility ranging phases.

The methodology utilizes the existing kernel modules for regime detection and performance metrics. Specifically, the Hurst exponent calculation in kernel/hurst.c identifies long-term persistence, while the Donchian breakout logic in kernel/donchian.c signals trend initiation. Mean reversion signals are derived from the synthetic mean reversion generator in kernel/synth_mean_reversion.c. Performance is evaluated using the multi-objective fitness function in kernel/fitness.c, which balances return, volatility, and maximum drawdown. The Calmar ratio penalty in kernel/fitness_calmar.c further penalizes strategies with excessive drawdown relative to returns.

Regime labeling assigns each time step to either a trend or reversion state based on the Hurst exponent threshold. Backtests run separately for each regime to isolate strategy-specific edge. The walk-forward validation logic in kernel/walkforward.c ensures out-of-sample integrity by expanding the training window over the 2023-2026 period. Results are aggregated to determine which strategy dominates under specific volatility regimes.

Acceptance criteria require real logic implementation in the target modules, not stubs. Tests must fail without the new regime-labeling logic. The host gate and CI pipeline must remain green. Evidence includes test output logs and the unified diff showing the integration of regime-specific performance tracking. This approach ensures robust, reproducible insights into strategy selection without risking capital or violating operational constraints.
