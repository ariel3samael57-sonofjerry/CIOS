# Draft Os M3 Syscall Abi Specification Do

<!-- drafted by the CIOS dev queue (job #1509, model tier large); merged on green CI, reported -->
## Draft OS M3 syscall ABI specification document

The M3 syscall ABI defines a stable, architecture-neutral interface between user tasks and the CIOS kernel. Current syscall.c implements a minimal vector table with fewer than twenty entries. M3 expands this to a versioned, capability-gated surface that supports process isolation, virtual memory, and asynchronous I/O without requiring a full POSIX layer.

Each syscall enters through a single entry point per architecture: syscall on x86_64, svc on aarch64, and ecall on riscv64. The register convention passes the syscall number in the first argument register and up to five arguments in subsequent registers. Return values use the standard result register; errors are signaled by a negative value in the range -1 to -4095, matching the kernel's internal errno space.

Versioning uses a major.minor scheme encoded in the high sixteen bits of the syscall number. Minor increments add new calls; major increments indicate ABI-breaking changes. A capability bitmap returned by sys_info(0) lets user space probe feature availability at runtime.

Memory management calls include vm_map, vm_unmap, vm_protect, and vm_alloc_phys for frame-backed mappings. Process control adds proc_spawn, proc_exit, proc_wait, and proc_signal. File and device I/O uses fd_read, fd_write, fd_ioctl, and fd_close with a per-process descriptor table. Networking exposes sock_create, sock_bind, sock_connect, sock_sendmsg, and sock_recvmsg. Time services provide clock_gettime, timer_create, and timer_settime.

All pointers are validated against the caller's address space before dereference. The kernel never copies more than PAGE_SIZE bytes per syscall without an explicit continuation token. This document is a research slice; no implementation is committed.
