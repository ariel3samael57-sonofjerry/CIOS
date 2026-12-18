# Document Seal Logging Interface Contract

<!-- drafted by the CIOS dev queue (job #15629, model tier large); merged on green CI, reported -->
## Document SEAL logging interface contract

The SEAL logging interface contract defines a minimal journaling path for kernel events in CIOS 0.99.0. It routes messages through syscall_journal_log and cios_journal_log to a ring buffer in observe.c and journal.c. All operations remain paper or testnet only. No mainnet activity, wallets, keys, or live orders are permitted.

The contract requires cios-model with the fallback chain gemini then groq then openrouter then local. Real logic must exist in the target file. Stubs, comments, or scaffolding are rejected. Tests must fail without the change. Host gate checks and CI must pass green before merge. Evidence consists of test output plus the exact unified diff that produced the result.

The interface accepts a const char message and an optional uint64 timestamp. It records entries without altering existing call sites in kernel.c, proc.c, or shell.c. Changes stay additive in Drive. Unified diffs must apply cleanly with git apply and respect the t3.micro load guard. No redundant output or retry loops are allowed. The contract enforces 120-300 word documentation sections that begin with a level-two heading and use only plain ASCII punctuation.
