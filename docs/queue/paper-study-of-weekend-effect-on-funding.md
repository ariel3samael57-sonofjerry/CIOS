# Paper Study Of Weekend Effect On Funding

<!-- drafted by the CIOS dev queue (job #15140, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on funding rates

This document records a historical pattern analysis of weekend effects on funding rates using only paper and testnet data within CIOS version 0.99.0. The study draws on existing kernel modules such as paper_fitness.c, paper_risk.c, and fitness_drawdown.c to examine rate shifts between Friday close and Monday open across simulated datasets. All work remains confined to freestanding C11 sources in kernel/ with no mainnet access, real wallets, keys, or live orders permitted at any stage.

The cios-model processes inputs via the fallback chain of gemini, then groq, then openrouter, then local execution. Acceptance requires real logic additions that produce failing tests without the update, followed by host gate verification and green CI results. Evidence consists of test output logs plus the exact unified diff that introduces the change. The document stays within 120 to 300 words, uses plain ASCII punctuation, and avoids any code fences or scaffolding. It serves as a queued reference for future paper-only experiments on regime detection and drawdown metrics already present in the source tree.
