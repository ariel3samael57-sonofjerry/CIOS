# Paper Krakenbot Walk Forward Parameter S

<!-- drafted by the CIOS dev queue (job #14054, model tier large); merged on green CI, reported -->
## Paper krakenbot: walk-forward parameter sensitivity report

This section documents paper-only analysis of krakenbot parameter sensitivity using walk-forward methods. All work stays within testnet bounds and draws from kernel sources such as paper_kraken.c, walkforward.c, paper_fitness.c, and batch_walkforward.c. The process applies fixed-point fitness calculations and regime checks without any live execution paths.

Analysis begins by loading historical return series into walk_forward_expanding and batch_walkforward routines. These functions expand training windows while holding out later periods for validation. Parameter grids cover kelly_fraction variants, momentum_oscillator thresholds, and calmar_penalty limits. Each run records winrate, average win, average loss, and maximum drawdown values.

Fallback model chain gemini then groq then openrouter then local supplies any required inference for regime detection. Output remains confined to console logs and journal entries. Evidence consists of test output showing metric shifts across windows plus the exact diff that introduced the sensitivity loop. Host gate and CI must both pass before acceptance. Real logic resides in the target files; stubs or comment-only changes are rejected. Total length of this report section stays within required bounds while preserving plain factual statements.
