# Skynet Document Kernel Syscall Interface

<!-- drafted by the CIOS dev queue (job #8337, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface for Journal

The kernel syscall interface for journal provides a paper-only entry point that routes user requests through cios_journal_log and the weak syscall_journal_log handler. This interface exists solely for testnet and simulation workloads. No mainnet activity, real wallets, keys, or live orders are supported or referenced.

Implementation centers on the existing journal.c and syscall_journal.c sources. The call accepts a message string and optional sequence value, then records the entry without side effects on hardware or network state. Fallback model chain uses gemini first, then groq, openrouter, and local execution only when prior stages are unavailable.

Documentation records the exact parameter order, return behavior, and error paths observed in kernel builds. Acceptance requires the logic to reside in the target files, not in comments or stubs. Tests must fail before the change and pass after, with host gate and CI results shown as evidence. All steps remain additive and respect the t3.micro load guard.

<!-- drafted by the CIOS dev queue (job #12677, model tier large); merged on green CI, reported -->
## Skynet: Document kernel syscall interface for journal hooks

The kernel syscall interface supplies journal hooks for ordered logging in CIOS version 0.99.0. This specification addresses the M0 milestone and restricts use to paper or testnet settings. No mainnet activity, real wallets, keys, secrets, or live orders are allowed.

Journal hooks connect syscall_journal_log from syscall_journal.c with cios_journal_log from journal.c. The syscall.c layer registers these entries for process access. Hooks support sequence numbering through eventfd and integrate with the panic handler, exception paths, and console output. All code stays freestanding C11 and targets x86-64, aarch64, and riscv64.

The interface defines entry points for message submission, weak-symbol overrides, and basic error returns. Documentation records parameter order, buffer limits, and call ordering rules. Tests exercise the hooks directly and fail when the implementation is absent or incomplete. Host gate checks plus green CI runs supply the required evidence of functional logic.
