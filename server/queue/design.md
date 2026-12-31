## Queue Subsystem Design

The CIOS queue subsystem coordinates work admission, scheduling, and completion across kernel services. The monitor in `queue_monitor.c` exposes a single predicate `queue_monitor(runnable, claimable, doc_gate)` that returns true when the runnable count exceeds the claimable threshold and the documentation gate permits admission. This function is called by the worker router before dispatching jobs to native workers.

`worker_router.c` implements the dispatch policy. It receives job descriptors, checks the queue monitor, and either forwards work to `cios_native_worker` or defers until capacity opens. The router maintains no persistent queues; backpressure flows through the monitor predicate into the caller.

The scheduler in `sched.c` provides the runnable count by tracking tasks in `TASK_RUNNING` state. `proc.c` updates this count on wakeup and sleep transitions. Claimable capacity derives from the configured worker pool size minus in-flight operations tracked in `service.c`.

Admission control is stateless: each subsystem queries the monitor independently. No central queue structure exists in the kernel tree. This avoids lock contention and keeps the fast path to a single branch prediction. The design assumes callers retry on rejection; exponential backoff lives in user-space agents, not in the kernel.

Timeout handling follows the ledger rule: if a backend worker exceeds its time slice, the router marks the job claimable again and selects the next available worker. No single call extends past the configured cap.
