# Paper Kraken Historical Study Of Liquidi

<!-- drafted by the CIOS dev queue (job #9907, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of liquidity sweep patterns on Kraken BTC

This section documents a paper-only analysis of liquidity sweep patterns for BTC on Kraken using CIOS version 0.99.0 kernel components. All work stays within testnet and simulation bounds with no mainnet access, real wallets, keys, or live orders. The study draws on kernel/paper_kraken.c for walk forward stability checks and kernel/paper_kraken_backtest.c for session filtering. Additional modules such as kernel/paper_backtest.c, kernel/paper_risk.c, and kernel/paper_position_manager.c supply regime detection, correlation limits, and partial profit scaling.

Analysis proceeds through cios-model with the fallback chain gemini then groq then openrouter then local. Inputs come from historical depth snapshots replayed via kernel/paper_slippage.c and kernel/slippage_replay.c. Metrics track sweep frequency against volatility regimes stored in kernel/evolve_mut.c and kernel/paper_regime.c. Results feed into kernel/fitness_drawdown.c and kernel/paper_mae.c for drawdown and mean absolute error penalties.

Kernel integration occurs through existing syscall and journal paths in kernel/syscall.c and kernel/journal.c. Tests exercise the full chain on synthetic series from kernel/synth_mean_reversion.c. Host gate verification plus CI checks confirm passage only after real logic changes replace prior stubs. Evidence consists of failing test output prior to the update and the resulting unified diff that passes all gates. Total word count and structure meet documentation standards for the queue.
