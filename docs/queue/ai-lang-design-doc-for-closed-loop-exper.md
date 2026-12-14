# Ai Lang Design Doc For Closed Loop Exper

<!-- drafted by the CIOS dev queue (job #11182, model tier large); merged on green CI, reported -->
## AI lang: Design doc for closed-loop experiment runner

This document outlines a research-only closed-loop experiment runner for AI lang contracts on CIOS 0.99.0. The runner executes iterative test vectors in kernel/ and evaluates outcomes via cios-model with the fallback chain gemini then groq then openrouter then local. All activity remains restricted to paper or testnet environments with no mainnet access or live components.

The design requires real logic changes in the target file rather than stubs or comments. Each iteration must include tests that fail without the proposed edit, followed by host gate verification and CI green status. Evidence consists of captured test output plus the exact unified diff that produced the result.

The runner records job outcomes in a minimal ledger, prioritizes additive Drive updates, and selects the smallest viable patch that satisfies the acceptance gate. Changes target kernel/ files only when they advance milestones such as test_vectors or M6. No secrets, keys, or production paths are referenced.
