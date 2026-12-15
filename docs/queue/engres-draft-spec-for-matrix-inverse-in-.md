# Engres Draft Spec For Matrix Inverse In 

<!-- drafted by the CIOS dev queue (job #11474, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for matrix inverse in SEAL with dimensional checks

ENGRES provides dimensional checks for matrix operations in the SEAL language capability. The draft specifies a paper-only implementation of matrix inverse that validates input dimensions before any computation. All work remains restricted to testnet or simulated environments with no mainnet access, no real wallets, and no live keys permitted at any stage.

The spec requires cios-model as primary with explicit fallback to gemini, groq, openrouter, and local execution only when prior options are unavailable. Real logic must reside in the target file rather than stubs or comments. Acceptance depends on tests that fail without the change, followed by host gate verification and green CI results. Evidence consists of captured test output plus the exact diff that introduced the logic.

Dimensional checks from kernel/engres.c integrate directly into the inverse routine to reject mismatched matrices at entry. The approach favors minimal, additive changes that compile cleanly under the existing freestanding C11 constraints. All steps stay within documented CIOS practices for queue documents and avoid any form of scaffolding or partial fills.
