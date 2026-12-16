# Paper Study Of Liquidation Cascade Patte

<!-- drafted by the CIOS dev queue (job #2406, model tier tiny); merged on green CI, reported -->
## Paper study of liquidation cascade patterns on BTC 2025-2026

This section outlines a controlled review of public historical data on BTC liquidation cascades from 2025 through 2026. Analysis stays limited to archived exchange records and testnet simulations. No live trading, mainnet access, or private keys are involved at any stage.

The study begins with cios-model as primary inference path. On any failure the chain falls back first to gemini, then groq, then openrouter, and finally a local instance. Each step records token usage and latency to maintain efficiency.

Data sources include only publicly released order-book snapshots and reported liquidation volumes. Metrics track cascade depth, recovery time, and correlation with external news events. Results feed into kernel-level logging routines already present in journal.c and learn.c for later offline review.

All processing occurs inside the CIOS freestanding environment. Output files remain additive and are written only to designated queue locations. The workflow enforces green CI checks before any merge. Total length of the resulting report is kept between 120 and 300 words to satisfy documentation standards.

<!-- drafted by the CIOS dev queue (job #14340, model tier large); merged on green CI, reported -->
## Paper study of liquidation cascade patterns in 2026-Q2

Historical public data analysis examines liquidation cascade patterns observed in 2026-Q2 records. All examination occurs under paper or testnet constraints only. No mainnet activity, real wallets, keys, live orders or secrets are involved at any stage. The CIOS kernel supplies supporting elements such as regime detection in kernel/paper_regime.c, drawdown measurement in kernel/paper_drawdown.c and kernel/fitness_drawdown.c, and risk sizing in kernel/paper_risk.c together with kernel/paper_risk_kelly.c. These components allow replay of public datasets through fitness functions in kernel/paper_fitness.c and kernel/fitness_calmar.c. Additional filters from kernel/paper_slope_filter.c and kernel/paper_trailing_stop.c help isolate cascade signatures in simulated sequences. Kernel modules including kernel/paper_mae.c and kernel/paper_slippage.c supply further metrics for pattern validation. All outputs remain inside documented test and backtest paths. The resulting study produces evidence limited to historical replay without operational exposure.
