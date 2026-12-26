# M2 Prior Art

<!-- drafted by the CIOS dev queue (job #592, model tier mid); merged on green CI, reported -->
## Research: prior art and design options for Scheduler and SMP (CIOS M2)

CIOS 0.99.0 already has kernel/sched.c (180 lines), kernel/proc.c (434 lines), kernel/cpu.c for CPUID, and kernel/pmm_portable.c for portable frame allocation. M2 should build on these files rather than add a large new subsystem. Linux shows the value of per-CPU run queues but also the cost of CFS complexity. seL4 favors a small priority scheduler with strong isolation. Redox, Haiku, and the BSDs show mixed designs: microkernel-style scheduling, hybrid fairness, and ULE-style interactivity. For CIOS, the minimal safe design is a single global run queue with a spinlock, round-robin or fixed-priority selection, one idle context per CPU, and explicit CPU topology from kernel/cpu.c. Split to per-CPU queues only after paper measurements show contention. Keep SMP bring-up staged: boot CPU only, then AP startup, then scheduler handoff. Use kernel/proc.c for task state and kernel/pmm_portable.c for per-CPU stacks. Avoid live EC2 image boot and keep all work paper/testnet-only. Do not push, open a PR, or merge before 2026-12-01 06:00 ET.

## Proposed roadmap items

- Survey SMP boot handoff options: Compare Linux, seL4, Redox, Haiku, and BSD documentation using free resources only.
- Define minimal scheduler invariants: Document global run queue locking, idle context, and task state transitions for kernel/sched.c.
- Model per-CPU topology: Use kernel/cpu.c CPUID data to describe AP discovery without booting an OS image on EC2.
- Draft contention test plan: Specify paper measurements that justify moving from a global queue to per-CPU queues.
- Review safety gates: Confirm paper/testnet-only scope and no GitHub push, PR, or merge before 2026-12-01 06:00 ET.
