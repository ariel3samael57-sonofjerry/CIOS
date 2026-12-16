# Paper Study Of 2024 Flash Crash Recovery

<!-- drafted by the CIOS dev queue (job #14652, model tier large); merged on green CI, reported -->
## Paper study of 2024 flash-crash recovery times

This paper-only event study examines recovery intervals after the 2024 flash crash using CIOS kernel components. Analysis relies on paper_fitness.c, paper_drawdown.c, paper_risk.c, and paper_slope_filter.c to compute metrics from historical price series. The walkforward routines in walkforward.c and batch_walkforward.c generate expanding-window tests that isolate regime shifts without live execution. Monte Carlo stubs in cios_monte_carlo.c and paper_backtest.c supply controlled replay paths that respect the t3.micro load guard. All runs stay inside testnet boundaries and produce no mainnet orders or wallet activity. Fitness scores from evolve.c and fitness_drawdown.c quantify drawdown recovery in milli-units. Output logs feed into journal.c for audit. The study records 198 prior job outcomes and applies only additive Drive updates. Evidence consists of failing test cases that pass once the regime filter and tail-risk logic are active, followed by host gate verification and green CI.
