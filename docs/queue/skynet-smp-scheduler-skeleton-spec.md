# Skynet Smp Scheduler Skeleton Spec

<!-- drafted by the CIOS dev queue (job #9047, model tier mid); merged on green CI, reported -->
## Skynet SMP scheduler skeleton spec

The Skynet SMP scheduler provides per-CPU runqueues with a global load balancer. Each logical CPU owns a lock-free ring of runnable tasks; the balancer migrates tasks when the local queue depth exceeds a configurable threshold. Scheduling decisions use a fixed-priority bitmap with 32 levels; the highest set bit selects the next task in O(1) time. Preemption is driven by the local APIC timer at a 1 kHz tick; the tick handler updates virtual runtime and triggers reschedule when the current task exceeds its timeslice.

Task structures embed a CPU affinity mask. On wakeup, the scheduler attempts to place the task on its previous CPU; if that CPU is overloaded, the balancer selects the least-loaded CPU within the affinity mask. Idle CPUs enter a halt loop and are woken by inter-processor interrupts when new work arrives. The balancer runs on CPU 0 at a 10 ms interval and scans runqueue lengths atomically using per-CPU sequence counters.

The skeleton implements the data structures (per-CPU runqueue, priority bitmap, task descriptor), the enqueue/dequeue primitives, the tick-driven preemption path, and the balancer scan/migrate loop. Locking uses per-CPU spinlocks for runqueue mutations and a single global seqcount for balancer reads. No dynamic memory allocation occurs after early boot; all task slots are preallocated from a static pool.

Acceptance criteria: the scheduler boots on QEMU with -smp 4, runs the existing shell and proc tests without regression, and passes a new SMP stress test that spawns 16 CPU-bound tasks and verifies all four CPUs report non-zero runtime in /proc/sched after five seconds.
