# Document Seal Journal Hook Edge Cases

<!-- drafted by the CIOS dev queue (job #9500, model tier large); merged on green CI, reported -->
## Document SEAL journal hook edge cases

This section extends the prior integration design document for SEAL journal hooks in CIOS version 0.99.0. It covers edge cases encountered during paper and testnet validation only. All work remains restricted to test environments with no mainnet activity, real wallets, keys, or live orders permitted at any stage.

Key edge cases include sequence number wraparound in multi-subscriber eventfd rings from kernel/eventfd.c, partial journal writes during high-frequency syscall calls in kernel/syscall_journal.c, and interaction failures between journal logging and the evolve fitness evaluator in kernel/evolve.c. Buffer cache contention arises when hooks access kernel/bcache.c under concurrent block device operations from kernel/block.c. Memory tracking leaks appear in long-running test vectors when hooks bypass the portable allocator in kernel/pmm_portable.c.

The chosen model chain runs cios-model first, then falls back through gemini, groq, openrouter, and local instances. Acceptance requires executable logic changes in the target files, failing tests that pass only after the update, and green CI results under the host gate. Evidence consists of captured test output paired with the minimal unified diff that implements the fix. All patches stay additive and apply cleanly via git apply without three-way merges.
