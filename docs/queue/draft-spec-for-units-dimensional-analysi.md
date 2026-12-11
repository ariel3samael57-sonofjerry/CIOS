# Draft Spec For Units Dimensional Analysi

<!-- drafted by the CIOS dev queue (job #8075, model tier large); merged on green CI, reported -->
## Draft spec for units/dimensional analysis in SEAL

This document outlines a paper-only language design for dimensional analysis inside SEAL. All work stays on testnet or simulated runs. No mainnet activity, wallets, keys, or live orders are permitted at any stage. The implementation uses the cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. Real logic must reside in the target module rather than stubs or comments. Tests are required to fail in the absence of the change and to pass after it, followed by host gate verification and green CI. Evidence consists of captured test output together with the exact diff that produced the result. The design adds unit tracking to expressions, enforces consistent dimensions during evaluation, and records mismatches for later review. Changes remain additive and confined to kernel sources already present in the tree. Acceptance occurs only after the full gate sequence completes without regression.
