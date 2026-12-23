# Paper Kraken Add Volatility Clustering S

<!-- drafted by the CIOS dev queue (job #16735, model tier mid); merged on green CI, reported -->
## Paper Kraken: Add volatility clustering study

This document specifies the addition of a volatility clustering study to the Paper Kraken backtest suite. The module analyzes historical volatility patterns to detect regime shifts in paper trading simulations. All execution remains on paper or testnet; no mainnet, real wallets, keys, secrets, or live orders are involved.

The implementation adds a new source file under kernel/ that computes rolling volatility metrics and identifies clustering periods using a GARCH-inspired approach adapted for fixed-point arithmetic. The study feeds regime labels into the existing walk-forward validator so that strategy fitness can be conditioned on volatility state. The cios-model tool drives generation with a fallback chain of gemini, groq, openrouter, then local inference; timeouts on any backend trigger immediate failover to the next.

Acceptance requires real logic in the target file - no stubs, comment-only placeholders, or scaffolding diffs. A new test in the kernel test suite must fail before the change and pass after. The host gate and CI pipeline must report green. Evidence submitted with the patch includes the unified diff and the test output showing the transition from failure to success.

The change follows the project's additive-only discipline: no existing files are deleted or overwritten. The diff is a minimal, recountable unified patch that applies with git apply. All arithmetic uses the kernel's fixed-point helpers; no floating-point dependencies are introduced. The module integrates with the existing paper_kraken_backtest.c and paper_kraken_filter.c entry points without modifying their public interfaces.
