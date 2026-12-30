# Paper Report On Session Based Volume Pat

<!-- drafted by the CIOS dev queue (job #17444, model tier mid); merged on green CI, reported -->
## [requeue #8671] Paper report on session-based volume patterns

This document outlines the requeue of issue #8671 regarding session-based volume pattern analysis. The original branch ec2/q-8671-paper-report-on-session-based-volume-pat is missing from both origin and local repositories. Consequently, the work has not landed. The primary objective is to implement a paper-only data study using krakenbot data. This study focuses on identifying volume patterns across different trading sessions.

The implementation must adhere to strict safety constraints. No mainnet access, real wallets, keys, or secrets are permitted. All operations remain within paper or testnet environments. The development process requires real logic in the target files. Stubs, comment-only changes, or scaffolding diffs are prohibited. Tests must fail without the specific code change to validate the implementation.

The model chain for this task follows a specific fallback order. The primary model is cios-model. If this fails, the system falls back to gemini, then groq, then openrouter, and finally local inference. This chain ensures reliability while respecting backend timeouts. If a backend times out, the system must fail over to the next remote in the chain rather than extending the call duration beyond the configured cap.

Acceptance criteria are strict. The host gate and CI must be green. Evidence of success includes test output and the unified diff showing the change. The diff must apply cleanly with git apply. Developers must verify current paths and targets before editing. This prevents conflicts with existing code structures. The goal is to produce a robust, tested, and safe paper report on volume patterns. This approach ensures that the kernel remains stable and that all changes are verifiable and reproducible. The focus remains on data integrity and logical correctness within the paper trading context.
