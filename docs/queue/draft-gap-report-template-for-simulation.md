# Draft Gap Report Template For Simulation

<!-- drafted by the CIOS dev queue (job #9424, model tier large); merged on green CI, reported -->
## Draft Gap Report Template for Simulation Stepping in CIOS Languages (ENGRES)

This research document outlines a template for identifying gaps in simulation stepping within CIOS kernel components. It applies to engineering applications under paper or testnet conditions only. The template draws from existing sources including kernel/engres.c for dimensional checks, kernel/cios_monte_carlo.c for random number handling, kernel/paper_backtest.c for mean-reversion logic, kernel/walkforward.c for price-based stepping, and kernel/fitness.c for performance metrics. 

Gaps are reported by comparing current implementations against required stepping behavior in freestanding C11 environments. Each report lists affected files from the kernel directory, notes line counts, and specifies missing logic such as regime detection or risk checks. Evidence consists of test output showing failures without the update and a unified diff that applies cleanly. 

The process requires host gate verification plus CI green status before any merge. Reports remain additive and reference only listed kernel modules like kernel/pareto.c or kernel/synth_mean_reversion.c. This approach ensures simulation stepping aligns with portable allocators and journal functions without introducing external dependencies. Total word count supports concise review cycles across multiple kernel areas.
