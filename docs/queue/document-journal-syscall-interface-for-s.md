# Document Journal Syscall Interface For S

<!-- drafted by the CIOS dev queue (job #12321, model tier large); merged on green CI, reported -->
## Journal Syscall Interface for Skynet Kernel

The Skynet kernel provides a journal syscall interface through kernel/journal.c and kernel/syscall_journal.c. This interface supports logging of kernel events in a freestanding C11 environment for x86_64, aarch64, and riscv64 targets. The primary entry point is cios_journal_log, which accepts a constant character pointer for the message text. A weak symbol syscall_journal_log allows optional overrides while maintaining a default path for message dispatch.

Related support appears in kernel/sys_journal_timestamp.c for timestamp generation during log writes. The design remains additive only and operates under paper or testnet constraints with no mainnet activity permitted. Callers must ensure messages stay within kernel heap limits enforced by the memory manager. Integration occurs via the syscall table in kernel/syscall.c, where journal operations receive vector assignment separate from file or network paths.

Testing requires host gate verification plus CI passage before any merge. The interface avoids live deployment paths and focuses on reproducible event capture for analysis tools. Evidence of correct behavior comes from test output confirming log persistence without side effects on scheduler or device drivers.
