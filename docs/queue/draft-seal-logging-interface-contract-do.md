# Draft Seal Logging Interface Contract Do

<!-- drafted by the CIOS dev queue (job #9123, model tier large); merged on green CI, reported -->
## Draft SEAL logging interface contract doc

This document defines the contract for SEAL logging interfaces in CIOS version 0.99.0. The interface centers on journal functions that record kernel events without exposing secrets or live credentials. All integration remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, or start-live commands are permitted under any circumstances.

The contract requires use of cios-model with the fallback chain gemini, then groq, then openrouter, then local. Real logic must reside in the target kernel sources such as journal.c and syscall_journal.c. Stubs, comment-only changes, or scaffolding are unacceptable. Tests must fail without the modification and pass after it. Host gate checks plus full CI must reach green status. Evidence consists of test output logs together with the exact diff that produced the result.

The design stays additive. Changes affect only workflow files or CI dependencies when needed. No existing tests are weakened. The resulting document stays between 120 and 300 words, uses plain ASCII, and begins with a level-two heading.
