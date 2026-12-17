# Document Skynet Syscall Interface

<!-- drafted by the CIOS dev queue (job #15463, model tier large); merged on green CI, reported -->
## Document Skynet syscall interface

The Skynet syscall interface supplies kernel entry points for user processes inside CIOS version 0.99.0. Kernel sources sit in kernel/syscall.c at 340 lines together with syscall_journal.c, sys_jmmap.c, sys_journal_timestamp.c, and sys_timer.c. These modules expose journal logging, memory mapping, timestamp services, and hardware timer access. All work stays limited to paper or testnet use. No mainnet activity, real wallets, or keys appear. The interface follows a cios-model fallback chain of gemini then groq then openrouter then local. Acceptance requires actual logic inside the target, tests that fail before the change, and both host gate and CI green. Evidence takes the form of test output plus the diff that produced the result. The document records only these facts from the source tree.
