# Cios Os Draft M2 Scheduler Design Spec

<!-- drafted by the CIOS dev queue (job #779, model tier mid); merged on green CI, reported -->
## CIOS OS: Draft M2 scheduler design spec

The M2 scheduler is a pre-emptive, priority-based round-robin engine that operates across all online CPUs in an SMP configuration. Each CPU maintains a local run-queue of ready threads; the global scheduler periodically balances these queues by migrating the highest-priority runnable thread from the most loaded CPU to the least loaded one. Thread priority is a static integer set at creation, with the kernel's idle thread holding the lowest priority.

Context switching follows a three-step sequence. First, the timer interrupt on the current CPU saves the full register set, including general-purpose registers, SIMD state, and the current stack pointer, into the thread's kernel stack frame. Second, the scheduler selects the next thread from the local run-queue (or, after load-balancing, from a remote queue) and updates the per-CPU current-thread pointer. Third, a low-level assembly stub restores the saved registers and performs an `iretq` to resume execution in the new thread's address space. Inter-processor interrupts (IPIs) are used to trigger remote rescheduling and to enforce lock-step updates of shared scheduler data structures, ensuring consistency without global locks.

The design avoids busy-waiting by relying on the hardware timer and IPI mechanisms, and it scales linearly with the number of CPUs up to the limits of the underlying memory subsystem. All operations are confined to the kernel's protected memory region, preserving isolation between user processes.
