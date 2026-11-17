# Sched

<!-- drafted by the CIOS dev queue (job #95, model tier mid); needs human review -->
## Scheduling policy

The CIOS kernel implements a priority-based round-robin scheduler located in `kernel/sched.c`. This module manages the execution order of active tasks, ensuring that higher-priority processes receive CPU time before lower-priority ones. When multiple tasks share the same priority level, the scheduler employs a round-robin strategy to distribute CPU time evenly among them. This approach prevents any single task from monopolizing the processor, thereby maintaining system responsiveness and fairness.

The scheduler maintains a queue of runnable tasks, organized by priority levels. Each task is assigned a time slice, which is the maximum duration it can execute before being preempted. When a task's time slice expires, the scheduler selects the next task from the same priority level. If no tasks remain at the current priority, the scheduler moves to the next lower priority level. This hierarchical structure ensures that critical system tasks, such as I/O handling or interrupt processing, are always serviced promptly.

Context switching is handled by saving the current task's state and restoring the state of the next selected task. The scheduler integrates with the kernel's memory management and process control blocks to facilitate this transition. By combining priority inheritance with round-robin time slicing, the CIOS scheduler provides a balanced approach to task management. This design supports both real-time and general-purpose workloads, making it suitable for the diverse applications running on the CIOS operating system. The implementation is compact and efficient, reflecting the kernel's focus on minimalism and performance.

<!-- drafted by the CIOS dev queue (job #91, model tier mid); needs human review -->
## Wait Queues

The CIOS kernel implements wait queues to allow processes to sleep efficiently without busy polling. This mechanism is central to the scheduler in `kernel/sched.c`, which manages task states and CPU allocation. When a process blocks on an I/O operation or a synchronization primitive, it is removed from the run queue and placed into a specific wait queue associated with that resource. The scheduler then selects another runnable task to execute, ensuring that CPU cycles are not wasted on spinning.

The wait queue structure maintains a list of sleeping tasks. When the awaited event occurs, such as data arriving on a socket or a disk read completing, the relevant driver or subsystem wakes up the tasks in the queue. These tasks are moved back to the run queue, making them eligible for scheduling again. This transition from sleeping to runnable is atomic to prevent race conditions. The scheduler uses priority levels and time slices to determine the next task to run, ensuring fair resource distribution.

This design supports the kernel's modular architecture, where drivers like `kernel/virtio_blk.c` or `kernel/tcp.c` can signal completion without directly manipulating the CPU state. By decoupling the blocking logic from the scheduling logic, the system maintains stability and responsiveness. The wait queue implementation is lightweight, relying on simple linked lists and state flags within the process control block. This approach minimizes overhead while providing robust synchronization for concurrent kernel operations. It ensures that the kernel remains responsive even when multiple processes are waiting for external events, adhering to the efficient resource management principles of the CIOS operating system.
