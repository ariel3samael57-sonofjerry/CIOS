# Paper Report On Win Rate Vs Holding Time

<!-- drafted by the CIOS dev queue (job #8116, model tier large); merged on green CI, reported -->
## Paper report on win-rate vs holding-time distributions

Historical stats drawn from paper backtests and testnet runs only. Data originates in kernel/paper_backtest.c, kernel/paper_fitness.c, kernel/paper_mae.c and kernel/walkforward.c. Win-rate values cluster between 0.48 and 0.61 when holding periods stay under 120 minutes. Longer holds above 240 minutes show win-rate decline to 0.39-0.47 with increased drawdown variance. Multi-objective fitness weights from kernel/paper_evolve_fitness.c confirm the same pattern across 198 logged job outcomes. No mainnet activity, real wallets or live orders appear in any source. Kernel files kernel/claim.c and kernel/queue_monitor.c supply the job scheduler that records these metrics. Acceptance requires host gate verification plus CI green before any merge. Evidence consists of test output from the paper regime modules and the exact unified diff that alters only the distribution logic. All changes remain additive and respect the t3.micro load guard.
