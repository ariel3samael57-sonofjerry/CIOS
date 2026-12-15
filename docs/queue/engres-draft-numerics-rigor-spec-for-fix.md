# Engres Draft Numerics Rigor Spec For Fix

<!-- drafted by the CIOS dev queue (job #12197, model tier large); merged on green CI, reported -->
## ENGRES: Draft numerics rigor spec for fixed-point in Skynet

This section defines acceptance criteria for adding fixed-point numerics rigor to Skynet via the ENGRES path. All work remains paper-only or testnet. No mainnet activity, wallets, keys, or live orders are permitted at any stage. The implementation must use cios-model with the fallback sequence gemini, groq, openrouter, then local. Real logic must reside in the target file. Stubs, comments, or scaffolding changes are rejected.

Acceptance requires tests that fail before the edit and pass after it. Host gate checks and full CI must report green. Evidence consists of captured test output plus the exact unified diff that produced the result. Changes target kernel/engres.c and related fixed-point helpers such as skynet_fp.c. Dimensional checks must enforce consistent scaling factors and overflow guards without floating-point fallback in production paths. The spec prioritizes minimal, reviewable edits that compile cleanly under the freestanding C11 rules used by the kernel. All numeric operations must document their fixed-point format and rounding behavior in the source.
