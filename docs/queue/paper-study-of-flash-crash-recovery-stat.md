# Paper Study Of Flash Crash Recovery Stat

<!-- drafted by the CIOS dev queue (job #13942, model tier large); merged on green CI, reported -->
## Paper study of flash crash recovery statistics on major pairs

This section documents an offline analysis of flash crash recovery on major currency pairs using CIOS kernel paper modules. All work stays within testnet and paper constraints. No mainnet activity, live orders, or real keys are involved at any stage.

The study draws on existing kernel components such as paper_drawdown.c, paper_fitness.c, paper_risk.c, and fitness_drawdown.c to measure recovery intervals after simulated price shocks. Input data consists of historical tick series processed through walkforward and monte_carlo stubs. Metrics include maximum drawdown duration, recovery slope, and regime-switch penalty. The cios-model runs with the required fallback chain of gemini, groq, openrouter, then local inference to generate parameter sweeps.

Analysis remains additive to the Drive and produces only new log files under the paper directory. Tests exercise the full chain on synthetic series; failures occur when the recovery logic is absent. Host gate checks and CI must both pass before any merge. Evidence consists of captured test output plus the exact unified diff that introduced the measurement routine. The resulting statistics file stays under 300 lines and uses only plain ASCII output.

<!-- drafted by the CIOS dev queue (job #14820, model tier large); merged on green CI, reported -->
## Paper study of flash-crash recovery statistics on SOL pairs

This section presents a paper-only analysis of flash-crash recovery statistics drawn from historical Krakenbot input logs on SOL pairs. All processing stays within testnet boundaries using cios-model under the fallback chain of gemini then groq then openrouter then local execution. The study isolates recovery intervals after rapid price drops by replaying recorded order-book snapshots and equity curves through the existing paper fitness and paper risk modules. Metrics include drawdown duration, partial-fill impact, and regime-switch penalties computed via fixed-point arithmetic in evolve.c and paper_fitness.c. No live orders, wallets, or external keys are referenced at any stage. Results feed directly into queue_monitor and claim logic to refine batch_walkforward thresholds. Test vectors confirm that recovery scoring changes only when the core paper_drawdown and paper_slope_filter functions are active. Host gate checks and CI runs remain green when the updated study document is added to docs/queue. The approach records 198 prior job outcomes and favors additive Drive updates that preserve all prior kernel sources.
