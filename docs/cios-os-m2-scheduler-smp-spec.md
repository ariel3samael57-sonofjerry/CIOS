# CIOS OS: M2 Scheduler and SMP Specification

<!-- CIOS queue job #688 (M2, S). Specification only; no code in this job. -->
<!-- Paper/design only. No mainnet, no wallets, no keys, no live trading. -->
<!-- Grounded in ec2/local-main-dec1 @ 1768303: kernel/sched.c, -->
<!-- kernel/include/kernel.h, kernel/include/waitq.h, -->
<!-- kernel/include/spinlock.h, kernel/include/arch_hal.h, kernel/pit.c, -->
<!-- kernel/cpu.c, kernel/syscall.c, docs/os/SCHED.md, docs/os/SMP.md, -->
<!-- docs/cios-os-m1-memory-management-spec.md (job #660). -->

## Summary

This is the M2 scheduler and SMP specification for the CIOS OS
kernel: a freestanding C11 kernel whose scheduler is currently a
uniprocessor, priority-based round-robin design in `kernel/sched.c`
(MAX_THREADS 32, 4 priority levels, per-level FIFO run queues, wait
queues, and a timer wait queue for `SYS_SLEEP`). M2 freezes that
uniprocessor scheduler as the baseline, specifies the spinlock
discipline that makes it SMP-safe, and specifies the multi-core
bring-up and per-CPU scheduling design that turns it into a real
SMP scheduler. Everything here is specified against what already
exists in the tree, with the gaps named explicitly as follow-up work.

The companion document is the M1 memory specification (job #660,
`docs/cios-os-m1-memory-management-spec.md`): it owns the PMM, VMM,
heap, slab, and COW-fork contracts. This spec owns the scheduler,
its queues, its locks, and the SMP bring-up. Where the two overlap
(PMM/slab locking, COW refcounts under SMP), this spec states the
scheduling-side requirements and defers the memory-side detail to
the M1 spec.

## Current state (what exists today)

- **Scheduler** (`kernel/sched.c`, x86_64 only — not in the aarch64
  or riscv64 builds): `sched_init()`, `sched_start()`,
  `sched_tick()`, `thread_create()`, `thread_yield()`,
  `thread_exit()`, `thread_set_priority()` /
  `thread_get_priority()`, `sched_report()`. Thread states:
  `THREAD_UNUSED`, `THREAD_READY`, `THREAD_RUNNING`,
  `THREAD_BLOCKED`, `THREAD_DEAD`. Thread 0 is the bootstrap/idle
  thread. Stacks are 16 KiB, allocated by `vmm_alloc_kstack()` (job
  #11), never by `kmalloc()`. The context switch is the assembly
  `context_switch()` (save old `rsp`, load new `rsp`, return).
- **Priorities** (job #96): 4 levels, `SCHED_PRIO_IDLE 0` ..
  `SCHED_PRIO_MAX 3`, default `SCHED_PRIO_DEFAULT 1`. One FIFO run
  queue per level; `pick_next()` takes the highest non-empty level
  and walks it round-robin (a thread that yields is re-queued at
  the tail). The effective quantum is one PIT tick: `sched_tick()`
  is called from the timer IRQ (`irq0_handler` in `kernel/pit.c`,
  100 Hz) and yields every tick.
- **Wait queues** (job #93): `struct waitq` in
  `kernel/include/waitq.h`, `WAITQ_MAX_WAITERS 32`,
  `waitq_init()` / `waitq_sleep()` / `waitq_wake()` /
  `waitq_wake_one()`. `waitq_sleep()` blocks the current thread
  (`BLOCKED` + yield, halting until the next IRQ) instead of
  spinning; it is a no-op before the scheduler starts or when no
  other thread can run. Waking a thread makes it `READY` and
  re-queues it at its priority level.
- **Timer wait queue** (job #94): `SYS_SLEEP` (syscall 21) no
  longer spins in the syscall: on x86_64 it calls
  `timer_sleep_until(wake_tick)`, which blocks the current thread
  on a list of sleepers with wake ticks (`TIMER_WAIT_MAX 32`);
  `timer_tick()`, called from `sched_tick()` before the yield,
  wakes expired sleepers back to `READY`. The non-x86_64 path keeps
  the old spin loop (no thread scheduler there). A sleep for a
  tick already past returns at once.
- **Spinlocks** (`kernel/include/spinlock.h`, jobs #99/#100):
  `spinlock_t` (`{ volatile uint32_t lock }`), `spin_lock()` /
  `spin_unlock()`, declared in `kernel/include/arch_hal.h` and
  implemented per-arch (`arch/x86_64/hal.c` via `xchg`,
  `arch/aarch64/hal.c` via `STLR`, `arch/riscv64/hal.c` via `.RL`
  atomics). A `spinlock_t` must be zero-initialised before use.
  The primitive exists and compiles on all three arches — but no
  kernel code calls it yet. M2 decides where the locks go.
- **SMP** (what exists): almost nothing. `kernel/cpu.c` detects
  APIC/x2APIC presence via CPUID (`cpu_has_apic()`); the syscall
  dispatch is single-threaded (`kernel/syscall.c` notes "no SMP
  yet"); `docs/os/SMP.md` holds the bring-up plan (below, §6);
  `kernel/include/waitq.h` and `kernel/include/slab.h` both name
  locking and per-CPU queues as SMP follow-ups. There is no AP
  trampoline, no LAPIC/IOAPIC driver, no per-CPU data, no IPI, and
  no per-CPU run queue in the tree.
- **Policy docs** (`docs/os/SCHED.md`, jobs #95/#91/#98): the
  priority round-robin policy, the wait-queue design, and the
  locking rules (spinlocks only for short critical sections, never
  held across blocking calls, IRQ-safe discipline, fixed lock
  ordering). This spec freezes those rules as requirements (§5)
  and notes where the policy doc over-claims: it describes
  priority inheritance and per-task time slices, neither of which
  is implemented (see §9).

## Goals and non-goals

## Goals (M2)

1. The uniprocessor scheduler's contract is frozen and testable:
   every queue transition, every priority rule, and every wake
   path has a defined behaviour on the host gate.
2. Every shared scheduler structure has a named lock (or a stated
   reason it needs none), a fixed position in one lock order, and
   an IRQ discipline — so the SMP port is a mechanical application of §5, not a redesign.
3. SMP bring-up is specified end-to-end (BSP → APs online →
   per-CPU scheduling → IPIs), with the per-CPU data model, the
   tick model, and the load-balancing policy named.
4. No M2 scheduler work breaks the M1 memory contracts: the PMM,
   slab, and COW paths stay correct when more than one CPU runs
   them.

## Non-goals (M2)

- A full load balancer with migration costs, cache-affinity
  heuristics, or NUMA awareness: M2 specifies per-CPU run queues
  plus a simple balancing rule (§6); the optimiser is M3.
- Real-time guarantees (deadlines, EDF, admission control):
  priorities are a scheduling hint with starvation rules, not a
  real-time contract.
- aarch64/riscv64 SMP: the SMP bring-up in §6 is x86_64 (LAPIC,
  INIT+SIPI). The other arches get their bring-up specified when
  their interrupt controllers (GIC, PLIC) land.
- No live trading, wallet, or key material ever passes through
  this subsystem; it is kernel scheduling only.

## Scheduler specification (uniprocessor baseline)

## Specification

- **Threads.** Fixed table, `MAX_THREADS 32`. A thread is
  `{ rsp, state, name[16], stack, entry, arg, prio }`. States are
  `UNUSED → READY → RUNNING → BLOCKED → READY … → DEAD`. Only the
  `RUNNING` thread executes; only `READY` threads sit in a run
  queue; `BLOCKED` threads sit in a wait queue or the timer list.
  `thread_create(fn, arg, name)` allocates the first free slot
  (reusing `DEAD` slots), builds the initial stack frame so the
  first `context_switch` "returns" into `thread_trampoline()`,
  starts the thread `READY` at `SCHED_PRIO_DEFAULT`, and queues
  it. `thread_exit()` marks the current thread `DEAD` and
  schedules the next `READY` thread, halting if none is runnable.
- **Priorities.** 4 levels: 0 is the idle level (thread 0, the
  bootstrap thread, runs there), 1 is the default for new
  threads, 3 is the highest. `thread_set_priority(id, prio)`
  clamps out-of-range values to `[0, 3]` and, for a `READY`
  thread, moves it between the per-level queues atomically with
  the change (remove at the old level, add at the new level); a
  `RUNNING` or `BLOCKED` thread simply records the new priority
  and is queued at that level when it next becomes `READY`.
  `thread_get_priority(id)` returns `-1` for an out-of-range id.
- **Run queues.** One FIFO queue per level, holding `READY`
  thread ids. Invariant: a thread is queued exactly when its
  state is `READY`. The queue operations are `runq_add()` (only
  for `READY` threads, duplicates refused) and `runq_remove()`.
  `pick_next()` scans levels from 3 down to 0, takes the head of
  the first non-empty level, and removes it (the picked thread is
  about to become `RUNNING`). Within a level the order is
  round-robin: a thread that yields is re-queued at the tail, so
  consecutive picks walk the queue. If every queue is empty,
  `pick_next()` returns the current thread (the idle thread keeps
  running).
- **Quantum and preemption.** The effective quantum is one PIT
  tick (10 ms at 100 Hz): `sched_tick()` runs in the timer IRQ
  and yields unconditionally, so a higher-priority `READY` thread
  preempts within one tick and same-level threads rotate one tick
  at a time. There is no separate per-thread quantum counter in
  M2; a thread that never yields and never blocks is still
  preempted every tick. (If a workload needs longer quanta, add a
  per-thread tick budget as an M3 tuning job — do not change the
  tick-driven yield.)
- **Yield.** `thread_yield()` is a no-op before `sched_start()`.
  Otherwise it picks the next thread; if the pick is the current
  thread it returns without switching. On a real switch the old
  thread goes `RUNNING → READY` (and is re-queued at its level)
  and the new thread goes `READY → RUNNING`, then
  `context_switch()` swaps stacks. `sched_tick()` calls
  `thread_yield()` after running `timer_tick()`.
- **Wait queues.** A `struct waitq` is a fixed list of up to 32
  waiter thread ids. `waitq_sleep(q)` enqueues the current
  thread, marks it `BLOCKED`, and yields (halting until the next
  IRQ instead of spinning); it returns immediately — without
  blocking — if the scheduler has not started, or if no other
  thread can run. `waitq_wake(q)` makes every waiter `READY` and
  re-queues each at its priority level, then empties the queue;
  `waitq_wake_one(q)` wakes only the head waiter. Waking a
  thread that is not `BLOCKED` is a no-op for that waiter.
- **Timer wait queue.** `timer_sleep_until(wake_tick)` enqueues
  `{ id, wake_tick }` (max 32 sleepers) and blocks the current
  thread. `timer_tick()` runs in timer-IRQ context before the
  yield: it wakes every sleeper whose `wake_tick` has been
  reached (state `READY`, re-queued, entry dropped) and compacts
  the list. `timer_sleep_until()` returns at once if the tick
  already passed; spins on `hlt` if the scheduler has not
  started; and spins instead of blocking unwakeably if the waiter
  list is ever full (unreachable with 32 threads and a 32-entry
  list, but the spin is the safe fallback). `SYS_SLEEP` (21)
  computes `timer_ticks() + n` and calls it on x86_64; the
  non-x86_64 path keeps the old spin loop.
- **Diagnostics.** `sched_report()` prints the thread table
  (id, name, state, priority) and the per-level run-queue
  lengths, for the kernel console and for tests.
- **Known limitations (M2 baseline, fix in follow-ups).**
  `waitq_sleep()` has a check-then-block race: a wake can land
  between the "any other thread ready?" check and the block, and
  the thread then sleeps until the next wake. It is benign on the
  uniprocessor (the timer IRQ still wakes the thread on its next
  event), but the SMP port must close it with the IRQ discipline of §5 (disable interrupts around check-and-block, or hold the
  wait-queue lock across both). Priority inheritance is described
  in the policy doc but NOT implemented: a low-priority thread
  holding a resource a high-priority thread waits on is not
  boosted, so priority inversion is possible until the
  inheritance job lands. The `waitq` and timer lists are fixed
  32-entry arrays with silent spin/no-op fallbacks when full;
  the M2 acceptance tests must cover the full-queue behaviour.

## Spinlock specification

## Specification

- **Primitive.** `spinlock_t` is `{ volatile uint32_t lock }`,
  zero-initialised before use (static storage or an explicit
  `= { 0 }`). `spin_lock()` spins until it acquires the lock;
  `spin_unlock()` releases it. Implementations are per-arch
  (`arch/x86_64/hal.c` `xchg`, `arch/aarch64/hal.c` `STLR`,
  `arch/riscv64/hal.c` `.RL` atomics) behind the `arch_hal.h`
  declarations; `kernel/include/spinlock.h` is only a thin
  wrapper so includers get the canonical declarations.
- **Where the locks go (M2).** One lock per shared structure,
  created when the structure becomes shared (SMP) or IRQ-shared
  (uniprocessor with interrupts):
  - `runq_lock` — the per-level run queues and the thread-state
    transitions that move threads in and out of them
    (`thread_yield`, `thread_exit`, `thread_set_priority`,
    `waitq_wake` / `wake_one`, `timer_tick`).
  - `waitq_lock` — one lock per wait queue, held across
    enqueue/wake and across the check-and-block in
    `waitq_sleep` (closes the race in §4).
  - `timer_lock` — the timer waiter list, held by
    `timer_sleep_until` and `timer_tick`.
  - `pmm_lock` — the PMM free list (M1 spec (PMM section) already names
    it; M2 makes it real once SMP lands).
  - `slab_lock` — one lock per slab size class, guarding that
    class's partial/full/empty lists (M1 spec (slab section): per-CPU caches
    replace the global lock once SMP lands; until then the
    per-class lock is the discipline).
  - `vmm_lock` — the page-table walker / address-space lists,
    held across map/unmap/clone operations (never across a fault
    that can re-enter the VMM — see below).
- **Discipline (from docs/os/SCHED.md #98, frozen here).**
  Spinlocks are for very short critical sections only. Never hold
  a spinlock across a call that can block, sleep, fault in
  memory, or call into console, VFS, network, or block drivers.
  Interrupt-safe locking: disable interrupts locally before
  taking a lock that an IRQ handler can also take, and restore
  the previous interrupt state on release, so a handler cannot
  deadlock against itself on the same CPU. Keep lock ordering
  fixed and avoid nested locks; where two locks are ever needed,
  acquire them in this documented order and release in reverse:
  `vmm_lock` → `pmm_lock` → `slab_lock` → `runq_lock` →
  `timer_lock` → `waitq_lock`. Do not add locking around code
  that is already single-threaded during boot; add it only where
  preemption or interrupts can touch the same structure.
- **What must NOT be locked.** The scheduler's own `current`
  pointer is per-CPU state (§6), not a shared structure: no lock,
  but no cross-CPU access either. The PMM refcount array (job
  #83, `refcounts[]` in `kernel/pmm.c`) is incremented and
  decremented in plain C today; under SMP every increment /
  decrement must be atomic (or under `pmm_lock`) or the COW
  fork path corrupts the parent — the SMP port must audit every
  `refcounts[]` access, not just the allocator entry points.
- **Testing.** Every lock gets a host-gate test that takes and
  releases it and a contention test (two threads hammering the
  same lock, verifying no lost update). A lock held across a
  blocking call is a test failure, caught by asserting the
  "never held across" list in code review, not by runtime
  detection — the discipline is a rule, the tests prove the
  sections are short.

## SMP bring-up specification

## Specification

- **Sequence (x86_64; refines docs/os/SMP.md).** The bootstrap
  processor (BSP) comes up in real mode, switches to protected
  mode, then to long mode, and enables the local APIC (LAPIC) and
  IOAPIC. It loads the AP trampoline code into low memory (below
  1 MiB) and sends an INIT IPI followed by a SIPI to each AP. Each
  AP receives the SIPI, switches to long mode, and jumps to the
  trampoline, which performs a minimal switch to the kernel entry
  point. Once all CPUs are online, the kernel sets up per-CPU data
  structures, initializes per-CPU stacks, and registers the CPUs
  with the scheduler. The scheduler then distributes tasks across
  the CPUs using per-CPU run queues. The IDT and GDT are populated
  with entries that support inter-processor interrupts (IPIs) and
  per-CPU stack switching. Timers from the PIT and APIC provide
  periodic ticks for each CPU, and the IOAPIC routes external
  interrupts to the appropriate CPUs. The APIC is enabled and
  interrupts are globally enabled only after every AP has
  reported online and its per-CPU state is initialised.
- **Detection first.** AP bring-up is gated on
  `cpu_has_apic()` (`kernel/cpu.c`, CPUID APIC/x2APIC flags).
  On a machine without a usable LAPIC, SMP is refused at boot
  and the kernel runs uniprocessor with a console message — it
  must never half-bring-up a second CPU. The CPU count is
  discovered from the ACPI MADT (or the multiboot info where
  available); a hardcoded CPU count is a bug.
- **Per-CPU data model.** Each CPU owns: its run queues (one FIFO
  per priority level, exactly as §4 but per-CPU), its `current`
  thread pointer, its timer waiter list, its APIC-timer state, and
  its idle thread. Shared across CPUs: the thread table (a thread
  belongs to exactly one CPU's run queue at a time; migration
  moves it under `runq_lock` of both CPUs, source lock first),
  the wait queues (a waiter wakes onto the CPU that runs the
  waker, or back onto its home CPU — the choice is recorded in
  the wait queue, not left to chance), and the PMM/VMM/slab structures of §5. Per-CPU data is accessed through a
  CPU-id-indexed array (or `gs`-base on x86_64); a CPU must never
  touch another CPU's run queue except through the migration
  path.
- **Per-CPU run queues and balancing.** Each CPU schedules from
  its own per-level queues with the §4 rules (highest non-empty
  level, round-robin within). A new thread is placed on the CPU
  with the shortest total run-queue length (ties: lowest CPU id).
  Balancing is deliberately simple in M2: when a CPU's run
  queues are empty and another CPU has more than one `READY`
  thread at any level, the idle CPU steals the tail thread of the
  lowest non-empty level of the busiest CPU (one steal per idle
  tick, under both CPUs' `runq_lock`s, source first). No
  cache-affinity or migration-cost accounting in M2; a thread
  that bounces is a tuning signal, not a correctness bug.
- **IPIs.** Two IPIs, both LAPIC-fixed, are specified: a
  reschedule IPI (sent to a CPU when a higher-priority thread
  becomes `READY` on its queues, or when a thread is migrated
  onto it) and a TLB-shootdown IPI (sent to all other CPUs when a
  page-table entry they may have cached is changed; the
  receiving CPU flushes its TLB before acknowledging). IPI
  handlers run with interrupts disabled on the receiving CPU and
  do the minimum (set a reschedule flag / flush TLB) before
  returning; the actual scheduling decision happens in the normal
  tick/yield path.
- **Ticks.** The BSP keeps the PIT as the system time source
  (100 Hz, `timer_ticks()`). Each AP runs its own APIC timer at
  the same 100 Hz rate for its `sched_tick()`; the APIC timer is
  calibrated against the PIT at bring-up. A CPU whose APIC timer
  is not yet calibrated does not schedule. `timer_sleep_until()`
  wake ticks are computed against the shared `timer_ticks()`
  counter, not per-CPU tick counts, so a sleeper wakes at the
  same absolute tick whichever CPU runs `timer_tick()`.
- **Shutdown and failure.** An AP that fails to come online
  within a bounded wait (10 SIPI retries, then give up) is marked
  offline and never scheduled on; the boot continues with the
  CPUs that did come up. A CPU that triple-faults after bring-up
  is a kernel panic (a dead CPU mid-schedule is unrecoverable in
  M2). There is no CPU hot-unplug in M2.

## Memory interaction under SMP

- **Slab.** The M1 spec already requires per-CPU caches once SMP
  lands: each CPU keeps a per-class freelist of recently freed
  objects, refilled from the global per-class lists under
  `slab_lock` and drained back when the cache grows past its cap.
  The global per-class lists stay the fallback path. A slab page
  is owned by exactly one CPU's cache at a time; moving a page
  between caches goes through the global lists.
- **PMM.** `pmm_alloc_frame()` / `pmm_free_frame()` are
  serialised by `pmm_lock` (M1 spec (PMM section)). The frame-ownership
  rule (every mapped page has exactly one owner) is unchanged;
  the audit is now `pmm_report()` per-CPU accounting plus the
  global count.
- **COW and refcounts.** `vmm_clone_user_as()` marks parent and
  child pages COW + read-only; `vmm_cow_fault()` breaks a COW
  page on a write fault. Under SMP two CPUs can fault on the same
  COW page concurrently: the fault path must hold `vmm_lock`
  across the check-and-remap (so the second fault sees the page
  already broken) and the PMM refcount decrement for the old
  frame must be atomic — otherwise the parent's page is freed
  while still mapped (the leak/corruption the M1 spec warns
  about in its ownership section). A failed COW allocation kills the faulting
  process; it never panics the kernel, on any CPU.
- **Stacks and guard pages.** Stack slots (`vmm_alloc_kstack()`,
  arena base `0x40000000`, one fixed slot per thread, lowest page
  unmapped as a guard) are allocated per-thread, not per-CPU, so
  no change under SMP — but the guard-page fault path must
  distinguish a kernel-thread stack overflow (panic, any CPU)
  from a user-thread one (kill that process).

## Testing and acceptance

- Host-gate tests must cover: priority ordering (higher level
  always beats lower, regardless of insertion order);
  round-robin fairness within a level (two same-level threads
  alternate); `thread_set_priority` moving a `READY` thread
  between levels and clamping out-of-range values; wait-queue
  sleep/wake/wake-one, including the no-op guards (scheduler not
  started, no other thread runnable); timer sleep (past tick is
  immediate, future tick wakes at the right tick, re-sleep after
  cleanup); the full-queue fallbacks (32 waiters, 32 timer
  sleepers); spinlock take/release and contention (no lost
  update); and `pmm_report()` / `vmm_report()` frame accounting
  balancing after every test (no leaked frames).
- QEMU SMP tests (new harness, not the host gate): boot with 2
  and 4 CPUs and verify every AP reports online; a
  high-priority thread placed on a busy CPU preempts within one
  tick; an idle CPU steals work from a busy CPU; a reschedule
  IPI wakes a sleeping CPU's scheduler; a TLB shootdown after a
  page-table change is acknowledged by all online CPUs; a COW
  fork followed by concurrent writes from two CPUs leaves the
  parent unchanged and the children with private copies.
- Acceptance for the M2 scheduler/SMP milestone: this spec plus
  the implementing jobs, all host-gate GREEN, the QEMU SMP tests
  passing at 2 and 4 CPUs, and the lock-ordering and IRQ
  disciplines of §5 demonstrated in code review (no lock held
  across a blocking call anywhere in `kernel/sched.c`).

## Open questions / follow-ups

- Priority inheritance (policy doc claims it; not implemented):
  specify the boost rule (boost the holder to the highest
  priority of any waiter, restore on release) and the lock it
  applies to — the wait-queue lock or a dedicated mutex — before
  any real-time workload depends on it.
- Quantum tuning: one PIT tick (10 ms) is the effective quantum
  today. Measure the deepest kernel paths (notably the journal
  and network paths, per the M1 spec) before deciding whether a
  per-thread tick budget is needed.
- Load-balancing policy: the M2 steal rule is intentionally
  naive. Measure steal rates and migration counts under load
  before adding affinity or cost models.
- APIC timer vs PIT: per-CPU APIC timers are specified here, but
  the PIT remains the time source. Decide in implementation
  whether the APIC timer also becomes the time source, and how
  drift between CPUs is handled.
- aarch64/riscv64 SMP bring-up (GIC, PLIC) — specify when those
  interrupt controllers land.
- `krealloc`, `mprotect`, file-backed `mmap` — M2 memory items
  from the M1 spec's follow-up list; they interact with the
  scheduler only through the VMM lock ordering in §5.
- Demand paging from disk / swap — explicitly out of scope until
  a block-device pager exists; do not design for it in M2.
