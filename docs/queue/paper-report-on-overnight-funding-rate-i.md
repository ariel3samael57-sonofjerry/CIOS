# Paper Report On Overnight Funding Rate I

<!-- drafted by the CIOS dev queue (job #12550, model tier large); merged on green CI, reported -->
## Paper report on overnight funding rate impact simulation

This paper-only study examines overnight funding rate effects on simulated positions using CIOS kernel components. The analysis runs entirely on testnet data with no mainnet access, real wallets, keys, or live orders. Core logic draws from paper_fitness.c for rolling beta stability checks, paper_backtest.c for mean-reversion via Bollinger percent B, and paper_risk.c for correlation limits. Additional modules include paper_drawdown.c for equity peak tracking, paper_slippage.c for depth-based cost replay, and fitness_drawdown.c for maximum drawdown computation. 

The simulation processes historical return series through walk_forward_expanding in backtest_walkforward.c and applies regime filters from paper_regime.c. Funding rate adjustments modify expected returns before fitness scoring in evolve.c and kraken_fitness.c. All steps remain freestanding C11 code under the t3.micro load guard. 

Test vectors confirm output stability when funding inputs vary. Host gate validation and CI checks pass only after the full change set. Evidence consists of captured test logs and the exact unified diff that introduced the rate impact path. The study stays additive to existing Drive files and avoids any deletion or overwrite.
