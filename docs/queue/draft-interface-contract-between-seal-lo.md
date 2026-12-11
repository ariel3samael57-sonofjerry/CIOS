# Draft Interface Contract Between Seal Lo

<!-- drafted by the CIOS dev queue (job #7981, model tier large); merged on green CI, reported -->
## Draft interface contract between SEAL logging and journal hook

The CIOS kernel supplies journal logging via kernel/journal.c which exports cios_journal_log accepting a constant character pointer for messages. A weak declaration appears in kernel/syscall_journal.c for syscall_journal_log that accepts an additional size parameter. SEAL logging attaches through this hook without modifying existing journal or syscall paths. All activity stays restricted to paper or testnet contexts with no mainnet access or live credentials permitted. Changes remain additive only and must preserve the t3.micro load guard. Acceptance requires host gate passage plus green CI results after any edit. Evidence consists of test output that fails without the hook and succeeds once the journal call is reached. The contract avoids stubs or comment-only placeholders and uses only facts from the listed kernel sources. Unified diffs must apply cleanly with git apply and respect the 100 to 450 word limit for any supporting document.
