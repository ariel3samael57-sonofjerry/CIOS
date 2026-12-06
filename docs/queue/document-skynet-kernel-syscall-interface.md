# Document Skynet Kernel Syscall Interface

<!-- drafted by the CIOS dev queue (job #2562, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface Overview

CIOS version 0.99.0 places kernel sources in the kernel directory using freestanding C11. The syscall interface is contained in kernel/syscall.c which holds 340 lines. This layer manages entry points from user mode into kernel services for process control, memory operations, and device access. It connects to kernel/proc.c at 434 lines for task handling, kernel/vmm.c at 401 lines for address spaces, kernel/vfs.c at 408 lines for file operations, and kernel/heap.c at 151 lines for allocation. Additional support comes from kernel/sched.c, kernel/console.c, and architecture files such as kernel/cpu.c. All work stays limited to paper or testnet conditions with no mainnet use. This initial slice records file locations and basic scope to assist M0 kernel tasks. Later parts will address specific entry points and return values.
