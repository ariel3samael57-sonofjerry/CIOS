# Document Seal Logging Hook Contract For 

<!-- drafted by the CIOS dev queue (job #6965, model tier large); merged on green CI, reported -->
## SEAL Logging Hook Contract for Journal Integration

SEAL logging hook contract defines a minimal interface for journal integration in CIOS version 0.99.0. The contract routes log events through cios_journal_log in kernel/journal.c while respecting paper or testnet boundaries only. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Implementation uses cios-model with the specified fallback chain of gemini, then groq, then openrouter, then local execution. Real logic must reside in the target file; stubs, comments, or scaffolding are rejected. Tests must fail without the change and pass after it, followed by host gate verification and green CI status. Evidence consists of test output plus the exact unified diff that applies cleanly.

The design slice limits scope to additive changes in kernel sources. Buffer sizes, sequence numbers from observe.c, and event rings remain unchanged unless required by the hook contract. All steps stay within documented limits for t3.micro load and scheduler priorities. Acceptance occurs only after full verification on the target slice.
