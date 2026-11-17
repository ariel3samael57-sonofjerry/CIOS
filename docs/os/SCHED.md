# Sched

<!-- drafted by the CIOS dev queue (job #95, model tier mid); needs human review -->
## Scheduling policy

The CIOS kernel implements a priority-based round-robin scheduler located in `kernel/sched.c`. This module manages the execution order of active tasks, ensuring that higher-priority processes receive CPU time before lower-priority ones. When multiple tasks share the same priority level, the scheduler employs a round-robin strategy to distribute CPU time evenly among them. This approach prevents any single task from monopolizing the processor, thereby maintaining system responsiveness and fairness.

The scheduler maintains a queue of runnable tasks, organized by priority levels. Each task is assigned a time slice, which is the maximum duration it can execute before being preempted. When a task's time slice expires, the scheduler selects the next task from the same priority level. If no tasks remain at the current priority, the scheduler moves to the next lower priority level. This hierarchical structure ensures that critical system tasks, such as I/O handling or interrupt processing, are always serviced promptly.

Context switching is handled by saving the current task's state and restoring the state of the next selected task. The scheduler integrates with the kernel's memory management and process control blocks to facilitate this transition. By combining priority inheritance with round-robin time slicing, the CIOS scheduler provides a balanced approach to task management. This design supports both real-time and general-purpose workloads, making it suitable for the diverse applications running on the CIOS operating system. The implementation is compact and efficient, reflecting the kernel's focus on minimalism and performance.
