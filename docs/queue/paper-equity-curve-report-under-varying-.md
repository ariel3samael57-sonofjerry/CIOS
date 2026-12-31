# Paper Equity Curve Report Under Varying 

<!-- drafted by the CIOS dev queue (job #17454, model tier tiny); merged on green CI, reported -->
## [requeue #8734] Paper equity curve report under varying commission tiers

This document defines the acceptance criteria for the paper equity curve report feature. The system must simulate historical trading data using varying commission tiers to evaluate strategy performance under different cost structures. All operations are strictly limited to paper or testnet environments. No mainnet access, real wallets, live trading, or secret keys are permitted. The implementation must use the cios-model with a fallback chain: gemini, then groq, then openrouter, then local.

The patch must contain real logic in the target file. Stubs, comment-only changes, or scaffolding diffs are rejected. Tests must fail without the change and pass with it. The host gate and CI must be green. Evidence includes test output and the unified diff. The original branch for this task is missing on origin and local, so the work has not landed. Verify current paths and targets before editing.

The report should calculate equity curves for each commission tier, showing how fees impact net returns. It must handle edge cases such as zero trades or negative equity. The output format should be machine-readable for downstream analysis. No secrets or keys may appear in the diff or logs. The solution must be minimal and complete, avoiding redundant code or prose. If a backend times out, fail over to the next remote in the chain rather than extending a single call. The final artifact must be a unified diff that applies cleanly with git apply. Ensure all hunks are recountable and complete. Do not weaken tests to hide failures. The goal is a robust, auditable paper trading report that accurately reflects commission impacts on equity.
