# Document Skynet Syscall Interface For M3

<!-- drafted by the CIOS dev queue (job #17331, model tier mid); merged on green CI, reported -->
## Skynet Syscall Interface for M3 ABI Milestone

The kernel provides syscall support through kernel/syscall.c at 340 lines. Related files include kernel/syscall_journal.c, kernel/sys_jmmap.c, kernel/sys_journal_timestamp.c, kernel/sys_timer.c, and kernel/skynet_fp.c. These implement journal logging, memory mapping, timestamp handling, hardware timer access, and fixed-point equality checks for the Skynet subsystem. All work remains paper or testnet only with no mainnet, wallets, keys, or live orders. The interface completes header-level specification for existing freestanding C11 kernel sources in the 0.99.0 release. Files such as kernel/panic_handler.c and kernel/self_evolve.c reference Skynet elements that rely on these syscall paths. Documentation focuses on ABI milestones without altering guards or introducing new logic. Current paths were verified against the listed source tree before any update. The section records only observed file sizes and brief descriptions to maintain accuracy for M3 progress tracking.
