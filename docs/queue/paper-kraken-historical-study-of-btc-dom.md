# Paper Kraken Historical Study Of Btc Dom

<!-- drafted by the CIOS dev queue (job #17536, model tier tiny); merged on green CI, reported -->
## [requeue #10181] Paper Kraken: Historical study of BTC dominance regime shifts

This document outlines the scope for a paper-only correlation study on Bitcoin dominance regime shifts. The work is strictly confined to historical data analysis and does not involve mainnet execution, live trading, real wallets, or secret management. The primary objective is to identify statistical patterns in BTC dominance transitions using historical market data.

The implementation must reside in the target kernel module with real, functional logic. Stub implementations, comment-only changes, or scaffolding diffs are prohibited and will fail acceptance criteria. The code must include tests that explicitly fail if the core logic is removed or altered, ensuring the change is substantive. The development environment must maintain a green CI status and pass the host gate before any merge is considered.

Evidence of completion requires providing the specific test output demonstrating the new logic passes and the unified diff showing the exact changes made. The original branch for this task was missing from both origin and local repositories, so the current file paths and targets must be verified before any edits are applied. This requeue emphasizes the need for anti-stub verification and proof of work.

The study will utilize the cios-model with a defined fallback chain: gemini, then groq, then openrouter, then local. This ensures robustness in the analysis pipeline. All operations remain within the paper or testnet constraints, with no interaction with live financial instruments. The focus is on rigorous, reproducible research that contributes to the CIOS knowledge base without introducing security risks or operational overhead.

The final deliverable is a concise, factual report on the observed regime shifts, supported by the verified code changes and test results. This approach aligns with the CIOS development practices, prioritizing minimal, correct solutions and avoiding redundant cycles. The documentation must be clear, concise, and free of unnecessary complexity, reflecting the no-waste principle.
