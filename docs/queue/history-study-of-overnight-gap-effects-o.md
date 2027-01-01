# History Study Of Overnight Gap Effects O

<!-- drafted by the CIOS dev queue (job #11775, model tier large); merged on green CI, reported -->
## History study of overnight gap effects on paper strategy returns

Analysis of 2025-2026 BTC data examines overnight gap impacts on paper strategy returns inside CIOS. All processing stays on paper or testnet with no mainnet activity. The workflow invokes cios-model using the fallback chain gemini then groq then openrouter then local. Kernel sources supply supporting logic from files such as kernel/paper_backtest.c for mean-reversion tests, kernel/paper_drawdown.c for equity peak checks, kernel/paper_fitness.c for MAE penalties, kernel/fitness_drawdown.c for maximum drawdown, and kernel/walkforward.c for regime stability. Real gap detection and return adjustment code integrates directly into target modules. Tests fail without the update and pass only after the change. Host gate plus CI stay green. Evidence consists of test output logs and the exact unified diff applied to the sources. Scheduler scores favor test_vectors at 0.57 for validation priority. Results report gap-adjusted fitness in milli-units across walk-forward windows while respecting load guards and additive drive rules.

<!-- drafted by the CIOS dev queue (job #17500, model tier mid); merged on green CI, reported -->
## [requeue #8862] History study of overnight gap effects on Kraken majors

This document outlines the requeue of task #8862, originally triaged on 2026-12-26. The original branch ec2/q-8862-history-study-of-overnight-gap-effects-o is missing from both origin and local repositories, confirming that no work was landed. The objective is to analyze historical overnight gap effects on Kraken major pairs using paper data only. This analysis supports krakenbot backtests and must remain strictly within paper or testnet environments. No mainnet access, real wallets, keys, or secrets are permitted. Live trading or order execution is prohibited.

The implementation requires real logic in the target module, not stubs, comment-only changes, or scaffolding diffs. Tests must be written to fail without the new logic, ensuring the change is substantive. The host gate and CI must pass before merging. Evidence includes test output and the unified diff showing the specific changes.

Before editing, verify current file paths and targets in the source tree. The kernel sources are in kernel/, written in freestanding C11. Relevant modules may include kernel/kraken_fitness.c, kernel/walkforward.c, or kernel/backtest_walkforward.c, depending on the specific gap analysis logic required. The patch must be a recountable unified diff that applies cleanly with git apply. Avoid 3-way merges when blobs are missing.

Use the cios-model with the fallback chain: gemini, then groq, then openrouter, then local. If a backend times out, fail over to the next remote in the chain rather than extending a single call beyond the configured cap. The document must stay between 120 and 300 words, use plain ASCII punctuation, and avoid code fences. The goal is a minimal, complete solution that earns its place without redundant calls or wasted tokens.
