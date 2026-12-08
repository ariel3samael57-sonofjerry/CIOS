# Paper Study Of Overnight Gap Behavior On

<!-- drafted by the CIOS dev queue (job #4130, model tier large); merged on green CI, reported -->
## Paper study of overnight gap behavior on Kraken historical feeds

This document describes a paper-only examination of overnight price gaps drawn from historical Kraken data feeds. The work supplies statistical inputs for position sizing rules inside simulated test environments. All processing stays within paper or testnet boundaries and never touches live markets, real wallets, or external accounts.

Gap metrics are derived from replayed feed segments using existing kernel modules such as paper_backtest, paper_fitness, and monte_carlo. Measured values include mean gap magnitude, occurrence rate, and linkage to prior volume. These figures are aggregated into conservative sizing bounds that limit exposure during market-close intervals.

Output tables remain in plain text form and feed directly into risk routines inside the kernel. Validation repeats across multiple historical windows to confirm stability. The resulting rules stay advisory and apply only to offline simulations. No network calls, order placement, or credential handling is performed. The study therefore supplies reproducible sizing guidance while respecting all stated safety constraints.
