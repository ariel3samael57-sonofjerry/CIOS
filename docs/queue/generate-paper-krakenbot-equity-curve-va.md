# Generate Paper Krakenbot Equity Curve Va

<!-- drafted by the CIOS dev queue (job #12053, model tier mid); merged on green CI, reported -->
## Generate paper krakenbot equity curve variance report

This document describes the variance analysis pipeline for paper equity curves produced by the krakenbot strategy. The pipeline runs entirely in paper or testnet mode; no mainnet connections, real wallets, private keys, or secrets are used. The analysis computes statistical variance metrics across multiple equity curve simulations to assess strategy stability under different market regimes.

The pipeline is invoked via the cios-model command with a fallback chain: gemini, then groq, then openrouter, then local inference. Each model receives the same prompt containing the equity curve data and variance computation requirements. Results from the first successful model are recorded; failures trigger the next fallback automatically.

Acceptance criteria require real computational logic in the target implementation - no stubs, comment-only functions, or scaffolding diffs. Unit tests must fail before the change and pass after it. The host gate and CI pipeline must both report green. Evidence submitted with the change includes the test output showing the before-and-after state and the unified diff that applies cleanly with git apply.

The variance report outputs mean, standard deviation, skewness, kurtosis, and confidence intervals for final equity, maximum drawdown, and Sharpe ratio across simulation runs. All computations use fixed-point arithmetic consistent with the kernel's freestanding C11 environment. The report is written to the journal subsystem for auditability and can be queried via the procfs interface.
