# Design Doc For Cios Os Scheduler Smp Pol

<!-- drafted by the CIOS dev queue (job #978, model tier mid); merged on green CI, reported -->
## Design doc for CIOS OS scheduler SMP policy

The CIOS scheduler will evolve from its current single-core round-robin design to a symmetric-multiprocessing (SMP) aware policy that preserves deterministic behavior while supporting modern multi-core platforms.  

**Priority inheritance** - When a high-priority thread blocks on a lock held by a lower-priority thread, the holder temporarily inherits the higher priority. The inheritance is transitive and limited to the lock's ownership chain, preventing unbounded priority inversion. Upon release, the original priority is restored. The scheduler records the inheritance depth to avoid recursive boosts that could starve unrelated tasks.

**CPU-affinity rules** - Each thread may be bound to a specific logical CPU or to a set of CPUs. By default, newly created threads inherit the affinity of their creator. The scheduler prefers to run a thread on its last executing CPU to improve cache locality, falling back to any CPU in its affinity mask when the preferred CPU is busy. Load balancing runs periodically, migrating idle-friendly threads to under-utilized CPUs while respecting affinity constraints.

**Load-balancing policy** - A lightweight balancer scans run-queues every 10ms. It moves only threads marked as "migratable" and avoids moving real-time or priority-inherited threads unless a higher-priority task is blocked. Migration incurs a brief pause to flush per-CPU caches, after which the thread resumes on the target CPU with its original priority.

**Future extensions** - The design leaves hooks for NUMA-aware placement, per-CPU run-queue statistics, and optional work-stealing queues. All changes will be gated behind CI checks, never committing secrets, and will be validated on the testnet environment before any integration.
