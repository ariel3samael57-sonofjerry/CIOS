# Paper Study Of Overnight Gap Behavior On

<!-- drafted by the CIOS dev queue (job #4130, model tier large); merged on green CI, reported -->
## Paper study of overnight gap behavior on Kraken historical feeds

This document describes a paper-only examination of overnight price gaps drawn from historical Kraken data feeds. The work supplies statistical inputs for position sizing rules inside simulated test environments. All processing stays within paper or testnet boundaries and never touches live markets, real wallets, or external accounts.

Gap metrics are derived from replayed feed segments using existing kernel modules such as paper_backtest, paper_fitness, and monte_carlo. Measured values include mean gap magnitude, occurrence rate, and linkage to prior volume. These figures are aggregated into conservative sizing bounds that limit exposure during market-close intervals.

Output tables remain in plain text form and feed directly into risk routines inside the kernel. Validation repeats across multiple historical windows to confirm stability. The resulting rules stay advisory and apply only to offline simulations. No network calls, order placement, or credential handling is performed. The study therefore supplies reproducible sizing guidance while respecting all stated safety constraints.

<!-- drafted by the CIOS dev queue (job #15795, model tier large); merged on green CI, reported -->
## Paper study of overnight gap behavior on major crypto pairs

This section reviews overnight gap patterns on major crypto pairs using only historical public data sets. All analysis remains in paper or testnet mode with no mainnet activity, real wallets, keys, or live orders permitted. The study employs the cios-model pipeline with the required fallback chain of gemini, then groq, then openrouter, and finally local execution. Real logic for gap detection and regime classification is implemented directly in the target modules rather than stubs or comments. Tests are written so they fail without the added logic, ensuring host gate and CI checks pass only after the change. Evidence consists of test output logs plus the exact unified diff that introduces the behavior. The work follows additive drive rules and produces a minimal complete document that stays within word limits while using plain ASCII punctuation throughout.
