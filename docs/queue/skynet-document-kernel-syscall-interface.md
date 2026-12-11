# Skynet Document Kernel Syscall Interface

<!-- drafted by the CIOS dev queue (job #8337, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface for Journal

The kernel syscall interface for journal provides a paper-only entry point that routes user requests through cios_journal_log and the weak syscall_journal_log handler. This interface exists solely for testnet and simulation workloads. No mainnet activity, real wallets, keys, or live orders are supported or referenced.

Implementation centers on the existing journal.c and syscall_journal.c sources. The call accepts a message string and optional sequence value, then records the entry without side effects on hardware or network state. Fallback model chain uses gemini first, then groq, openrouter, and local execution only when prior stages are unavailable.

Documentation records the exact parameter order, return behavior, and error paths observed in kernel builds. Acceptance requires the logic to reside in the target files, not in comments or stubs. Tests must fail before the change and pass after, with host gate and CI results shown as evidence. All steps remain additive and respect the t3.micro load guard.
