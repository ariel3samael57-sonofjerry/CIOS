## Skynet kernel syscall interface

Job 2563 part-B and job 1589 drafts overlap at this path. PR 2121 superseded by mainline content. Close PR without merge. No further changes required on ec2/q-1589 branch. CI remains green.
# Document Skynet Kernel Syscall Interface

<!-- drafted by the CIOS dev queue (job #2562, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface Overview

CIOS version 0.99.0 places kernel sources in the kernel directory using freestanding C11. The syscall interface is contained in kernel/syscall.c which holds 340 lines. This layer manages entry points from user mode into kernel services for process control, memory operations, and device access. It connects to kernel/proc.c at 434 lines for task handling, kernel/vmm.c at 401 lines for address spaces, kernel/vfs.c at 408 lines for file operations, and kernel/heap.c at 151 lines for allocation. Additional support comes from kernel/sched.c, kernel/console.c, and architecture files such as kernel/cpu.c. All work stays limited to paper or testnet conditions with no mainnet use. This initial slice records file locations and basic scope to assist M0 kernel tasks. Later parts will address specific entry points and return values.

## Document Skynet kernel syscall interface (part B: remainder)
The kernel syscall interface centers on kernel/syscall.c with its 340 lines of implementation. This file handles core entry points for user space requests in the freestanding C11 environment. Related support appears in kernel/user.c at 71 lines for user context management and kernel/proc.c at 434 lines for process state transitions. Kernel/vfs.c at 408 lines supplies file and descriptor operations that syscalls invoke. Kernel/fd.c at 547 lines extends descriptor handling. Kernel/socket.c at 151 lines and kernel/shm.c at 128 lines cover network and shared memory paths. Kernel/eventfd.c at 19 lines provides event signaling. All work remains limited to paper or testnet contexts with no mainnet exposure. The interface integrates with kernel/kernel.c at 286 lines for overall dispatch. Documentation draws strictly from listed source sizes and descriptions to support M0 kernel progress without introducing external details.
