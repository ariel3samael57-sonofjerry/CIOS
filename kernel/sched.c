#include "include/kernel.h"
#include "include/proc.h"
#include "include/waitq.h"

#define MAX_THREADS     32
#define STACK_SIZE      (16 * 1024)
#define THREAD_NAME_LEN 16

enum thread_state {
    THREAD_UNUSED = 0,
    THREAD_READY,
    THREAD_RUNNING,
    THREAD_BLOCKED,
    THREAD_DEAD
};

struct per_cpu {
    int current;
    int num_threads;
    int sched_enabled;
};

struct thread {
    uint64_t rsp;                       /* saved stack pointer */
    enum thread_state state;
    char name[THREAD_NAME_LEN];
    uint8_t *stack;                     /* base of stack allocation */
    thread_fn entry;
    void *arg;
    int prio;                           /* scheduling priority 0..SCHED_PRIO_MAX */
    uint64_t cr3;                       /* user address space (0 = kernel thread) */
    int pid;                            /* user proc this thread runs (0 = kernel) */
    uint64_t iflags;                    /* saved RFLAGS (IF) for IRQ-safe yield */
    uint64_t exit_rsp;                  /* user-mode exit frame (per-thread) */
    uint64_t exit_rbp;                  /*   exit_rbp follows exit_rsp (+8) */
};

static struct thread threads[MAX_THREADS];
static int current;
static int num_threads;
static int sched_enabled;

/* Per-level run queues (M2, job #96): runq[level] is the FIFO of
 * READY thread ids at that priority; see section 4 for the
 * helpers. SCHED_PRIO_LEVELS comes from kernel/include/kernel.h. */
static int runq[SCHED_PRIO_LEVELS][MAX_THREADS];
static int runq_len[SCHED_PRIO_LEVELS];
static void runq_add(int id);
static void runq_remove(int id);

/* Assembly context switch: save old rsp, load new rsp, return */
extern void context_switch(uint64_t *old_rsp, uint64_t new_rsp);

/* The boot thread's dedicated kernel stack lives in .bss (entry.asm);
 * RSP0 points at its top until the scheduler takes over. */
extern uint8_t tss_stack_top[];

/* ---- IRQ-safe scheduler core (kernel fix pass, 2026-11-29) ----
 * Two distinct bugs made `current` unreliable under preemption and
 * stalled the compositor after fork:
 * (A) TSS RSP0 was set once at boot to the single shared tss_stack
 *     and never updated on thread switch (gdt_set_kernel_stack was
 *     never called). Every thread's syscalls/IRQs therefore landed
 *     on the same 16 KiB stack, so two threads in syscalls at once
 *     overwrote each other's frames -- and every saved
 *     threads[i].rsp pointed into that one shared stack. The
 *     compositor's saved context got overwritten by the launcher's
 *     and it never resumed its main loop. Fix: point RSP0 at the
 *     incoming thread's own kernel stack in switch_cr3_for().
 * (B) thread_yield() manipulated `current`, the run queues and
 *     thread states with interrupts enabled. A timer IRQ can fire
 *     mid-yield (syscalls run with IF=1; the 0x80 trap gate does
 *     not clear IF) and re-enter thread_yield via sched_tick while
 *     `current` is already set to `next` and the queues are
 *     half-updated. The nested yield then marks the not-yet-run
 *     thread READY, re-queues it, and saves the IRQ handler's stack
 *     pointer into that thread's rsp slot. Fix: disable interrupts
 *     for the yield's critical section, saving IF into the thread
 *     struct (a local would be clobbered: after context_switch we
 *     run on another thread's stack) and restoring the RESUMING
 *     thread's saved IF after the switch. The phase-1 cli/popf
 *     attempt failed exactly because it kept the flags in a local.
 *     Uniprocessor: disabling IF is sufficient mutual exclusion
 *     (only IRQ handlers can preempt). */
static inline uint64_t irq_save(void) {
    uint64_t f;
    __asm__ volatile ("pushfq; pop %0" : "=r"(f));
    __asm__ volatile ("cli" ::: "memory");
    return f;
}
static inline void irq_restore(uint64_t f) {
    __asm__ volatile ("push %0; popfq" : : "r"(f) : "memory", "cc");
}

/* Pointer to the current thread's user-mode exit frame slot
 * (exit_rsp, with exit_rbp at +8). enter_user_mode /
 * return_from_user store the kernel stack there instead of in
 * globals, so one thread entering user mode cannot clobber
 * another's exit frame. */
uint64_t *sched_exit_frame_slot(void) {
    return &threads[current].exit_rsp;
}

/* Called when a thread's entry function returns */
static void thread_trampoline(void) {
    struct thread *t = &threads[current];
    if (t->entry)
        t->entry(t->arg);
    thread_exit();
}

void sched_init(void) {
    for (int i = 0; i < MAX_THREADS; i++) {
        threads[i].state = THREAD_UNUSED;
        threads[i].stack = 0;
    }
    /* Thread 0 is the bootstrap / idle thread (current stack) */
    current = 0;
    threads[0].state = THREAD_RUNNING;
    /* The boot thread becomes the first user process (the
     * compositor). IDLE priority starved it once a DEFAULT-priority
     * fork child existed, so the compositor never ran after fork.
     * Give it DEFAULT so both threads share the CPU. */
    threads[0].prio = SCHED_PRIO_DEFAULT;
    for (int level = 0; level < SCHED_PRIO_LEVELS; level++)
        runq_len[level] = 0;
    threads[0].rsp   = 0;   /* not used for current */
    /* Thread 0 runs on the boot stack before user mode, but its
     * syscalls/IRQs land on RSP0. Give it the dedicated tss_stack
     * (16 KiB, same size as a kstack slot) as its kernel stack so
     * switch_cr3_for can point RSP0 at it like any other thread. */
    threads[0].stack = (uint8_t *)((uintptr_t)tss_stack_top - STACK_SIZE);
    for (int i = 0; i < THREAD_NAME_LEN - 1 && "idle"[i]; i++)
        threads[0].name[i] = "idle"[i];
    threads[0].name[4] = 0;
    num_threads = 1;
    sched_enabled = 0;
}

int thread_create(thread_fn fn, void *arg, const char *name) {
    int id = -1;
    for (int i = 1; i < MAX_THREADS; i++) {
        if (threads[i].state == THREAD_UNUSED ||
            threads[i].state == THREAD_DEAD) {
            id = i;
            break;
        }
    }
    if (id < 0)
        return -1;

    uint8_t *stack = (uint8_t *)vmm_alloc_kstack(id);
    if (!stack)
        return -1;

    struct thread *t = &threads[id];
    t->stack = stack;
    t->entry = fn;
    t->arg   = arg;
    /* Do NOT mark READY/queue yet: the caller (proc_fork) must set
     * cr3+pid first. A thread that runs with pid 0 makes
     * sched_current_pid() return 0, so proc_current() falls back to
     * the global current_pid and exec replaces the WRONG proc
     * (the launcher replaced pid 3, the compositor, instead of
     * pid 4). Call thread_start(id) once it is fully configured. */
    t->state = THREAD_BLOCKED;
    t->prio  = SCHED_PRIO_DEFAULT;
    t->cr3   = 0;
    t->pid   = 0;

    for (int i = 0; i < THREAD_NAME_LEN - 1; i++) {
        t->name[i] = name ? name[i] : 0;
        if (!name || !name[i]) {
            t->name[i] = 0;
            break;
        }
    }
    t->name[THREAD_NAME_LEN - 1] = 0;

    /*
     * Build an initial stack frame that context_switch can "return" into.
     * Layout (growing down):
     *   [ret addr = thread_trampoline]
     *   [saved rbp = 0]
     *   [rbx,r12,r13,r14,r15 = 0]   (callee-saved)
     */
    uint64_t *sp = (uint64_t *)(stack + STACK_SIZE);
    *--sp = (uint64_t)thread_trampoline;  /* return address */
    *--sp = 0;                            /* rbp */
    *--sp = 0;                            /* rbx */
    *--sp = 0;                            /* r12 */
    *--sp = 0;                            /* r13 */
    *--sp = 0;                            /* r14 */
    *--sp = 0;                            /* r15 */
    t->rsp = (uint64_t)sp;

    if (id >= num_threads)
        num_threads = id + 1;
    return id;
}

/* Mark a thread created by thread_create READY and queue it, now
 * that the caller has set its cr3/pid. */
void thread_start(int id) {
    if (id < 0 || id >= MAX_THREADS)
        return;
    if (threads[id].state != THREAD_BLOCKED)
        return;
    threads[id].state = THREAD_READY;
    runq_add(id);
}

/* ---- Priority levels and per-level run queues (M2, job #96) ---- */

/* One FIFO run queue per priority level. A thread is queued exactly
 * when its state is THREAD_READY: thread_create, thread_yield (old
 * thread going READY), waitq_wake/wake_one and timer_tick add it;
 * pick_next removes the thread it returns (now RUNNING). RUNNING
 * and BLOCKED threads are never queued. The effective quantum is
 * one PIT tick: sched_tick yields every tick, and pick_next then
 * runs the highest-priority READY thread. Priority inheritance is
 * NOT implemented here (the policy doc describes it as design);
 * that is a follow-up. */
static void runq_add(int id) {
    if (id < 0 || id >= MAX_THREADS)
        return;
    if (threads[id].state != THREAD_READY)
        return;
    int level = threads[id].prio;
    if (level < 0)
        level = 0;
    if (level > SCHED_PRIO_MAX)
        level = SCHED_PRIO_MAX;
    for (int i = 0; i < runq_len[level]; i++) {
        if (runq[level][i] == id)
            return;  /* already queued */
    }
    if (runq_len[level] >= MAX_THREADS)
        return;
    runq[level][runq_len[level]++] = id;
}

static void runq_remove(int id) {
    if (id < 0 || id >= MAX_THREADS)
        return;
    int level = threads[id].prio;
    if (level < 0)
        level = 0;
    if (level > SCHED_PRIO_MAX)
        level = SCHED_PRIO_MAX;
    for (int i = 0; i < runq_len[level]; i++) {
        if (runq[level][i] == id) {
            for (int j = i; j + 1 < runq_len[level]; j++)
                runq[level][j] = runq[level][j + 1];
            runq_len[level]--;
            return;
        }
    }
}

void thread_set_priority(int id, int prio) {
    if (id < 0 || id >= MAX_THREADS)
        return;
    if (prio < 0)
        prio = 0;
    if (prio > SCHED_PRIO_MAX)
        prio = SCHED_PRIO_MAX;
    if (threads[id].state == THREAD_READY)
        runq_remove(id);  /* uses the old prio to find the queue */
    threads[id].prio = prio;
    if (threads[id].state == THREAD_READY)
        runq_add(id);
}

int thread_get_priority(int id) {
    if (id < 0 || id >= MAX_THREADS)
        return -1;
    return threads[id].prio;
}

static int pick_next(void) {
    /* Highest non-empty level first; FIFO within the level (a
     * thread that yields is re-queued at the tail, so consecutive
     * picks walk the queue -- round-robin). The picked thread
     * leaves its run queue: it is about to become RUNNING. */
    for (int level = SCHED_PRIO_MAX; level >= 0; level--) {
        while (runq_len[level] > 0) {
            int id = runq[level][0];
            for (int j = 0; j + 1 < runq_len[level]; j++)
                runq[level][j] = runq[level][j + 1];
            runq_len[level]--;
            if (threads[id].state == THREAD_READY)
                return id;
            /* Queued but not READY: dropped; try the next in line. */
        }
    }
    return current;   /* stay on current (or idle) */
}

/* Switch CR3 to the given thread's address space (kernel CR3 for
 * kernel threads). The context switcher never touched CR3, so the
 * kernel could only run one user address space at a time; fork
 * children could never run. */
static void switch_cr3_for(int id) {
    uint64_t c = threads[id].cr3;
    if (!c)
        c = proc_kernel_cr3();
    if (c)
        vmm_set_cr3(c);
    /* current_pid is a global but each thread runs a different proc;
     * without this, syscalls that consult proc_current() (e.g. the
     * display-owner check) see the previously-run proc, so the
     * compositor can no longer draw once the launcher has run. */
    if (threads[id].pid != 0)
        proc_set_current(threads[id].pid);
    /* Point TSS RSP0 at this thread's kernel stack. Without this,
     * every thread's syscalls/IRQs land on the single shared
     * tss_stack, so two threads in syscalls at once overwrite each
     * other's frames and the saved threads[i].rsp values (all
     * pointing into tss_stack) collide. RSP0 must track the
     * running thread. Set here, inside thread_yield's IRQ-disabled
     * critical section, so no IRQ can fire between the set and the
     * context switch and land on the wrong stack. */
    if (threads[id].stack)
        gdt_set_kernel_stack((uint64_t)threads[id].stack + STACK_SIZE);
}

void thread_set_cr3(int id, uint64_t cr3) {
    if (id >= 0 && id < MAX_THREADS)
        threads[id].cr3 = cr3;
}

void thread_set_current_cr3(uint64_t cr3) {
    threads[current].cr3 = cr3;
}

/* Return the pid of the currently-running thread (authoritative
 * for proc_getpid); 0 if the scheduler has no pid for it yet. */
int sched_current_pid(void) {
    if (current < 0 || current >= MAX_THREADS)
        return 0;
    return threads[current].pid;
}

void thread_set_pid(int id, int pid) {
    if (id >= 0 && id < MAX_THREADS)
        threads[id].pid = pid;
}

void thread_set_current_pid(int pid) {
    threads[current].pid = pid;
}

void thread_yield(void) {
    if (!sched_enabled)
        return;

    /* Make the yield atomic w.r.t. the timer IRQ (see the
     * IRQ-safe scheduler core note above). Save IF into the
     * thread struct -- a local would not survive context_switch. */
    threads[current].iflags = irq_save();
    int next = pick_next();
    if (next == current) {
        irq_restore(threads[current].iflags);
        return;
    }

    struct thread *old = &threads[current];
    struct thread *nw  = &threads[next];

    if (old->state == THREAD_RUNNING) {
        old->state = THREAD_READY;
        runq_add(current);
    }
    nw->state = THREAD_RUNNING;

    int prev = current;
    current = next;
    switch_cr3_for(next);
    context_switch(&threads[prev].rsp, nw->rsp);
    /* Resumed here as `current` (== next): restore this thread's
     * saved interrupt flag. */
    irq_restore(threads[current].iflags);
}

void thread_exit(void) {
    threads[current].state = THREAD_DEAD;
    /* Never return – switch away permanently */
    for (;;) {
        uint64_t f = irq_save();
        int next = pick_next();
        if (next != current && threads[next].state == THREAD_READY) {
            threads[next].state = THREAD_RUNNING;
            int prev = current;
            current = next;
            switch_cr3_for(next);
            /* No irq_restore here: the resuming thread restores its
             * own saved IF in its thread_yield. This thread is dead
             * and never resumes. */
            context_switch(&threads[prev].rsp, threads[next].rsp);
            /* not reached */
        }
        irq_restore(f);
        /* Re-enable interrupts before halting so a timer IRQ can
         * wake a sleeper and make a thread READY. */
        __asm__ volatile ("sti");
        __asm__ volatile ("hlt");
    }
}

/* ---- Wait queues (M2, job #93) ---- */

void waitq_init(struct waitq *q) {
    if (!q)
        return;
    q->count = 0;
    for (int i = 0; i < WAITQ_MAX_WAITERS; i++)
        q->waiters[i] = -1;
}

static void waitq_remove(struct waitq *q, int id) {
    for (int i = 0; i < q->count; i++) {
        if (q->waiters[i] == id) {
            for (int j = i; j + 1 < q->count; j++)
                q->waiters[j] = q->waiters[j + 1];
            q->count--;
            q->waiters[q->count] = -1;
            return;
        }
    }
}

static int waitq_other_ready(void) {
    for (int i = 0; i < MAX_THREADS; i++) {
        if (i != current && threads[i].state == THREAD_READY)
            return 1;
    }
    return 0;
}

void waitq_sleep(struct waitq *q) {
    if (!q || !sched_enabled)
        return;
    /* If no other thread can run, blocking would strand the CPU
     * with nothing left to wake us: stay runnable instead. This
     * mirrors proc_sleep()'s no-other-runnable guard. */
    if (!waitq_other_ready())
        return;
    /* Capture the caller once; `current` changes on yield. */
    int me = current;
    /* The waitq list is also touched from IRQ context (waitq_wake
     * can run in an IRQ handler); disable interrupts around the
     * enqueue + state change so a wake cannot interleave halfway.
     * No context switch happens inside this section, so a local
     * flags save is safe here (unlike thread_yield). */
    uint64_t f = irq_save();
    if (q->count < WAITQ_MAX_WAITERS) {
        int present = 0;
        for (int i = 0; i < q->count; i++) {
            if (q->waiters[i] == me)
                present = 1;
        }
        if (!present)
            q->waiters[q->count++] = me;
    }
    threads[me].state = THREAD_BLOCKED;
    irq_restore(f);
    /* Yield until woken. thread_yield() returns at once when no
     * other READY thread exists, so halt until the next IRQ (which
     * may wake us) instead of spinning. */
    while (threads[me].state == THREAD_BLOCKED) {
        thread_yield();
        __asm__ volatile ("hlt");
    }
    waitq_remove(q, me);
}

void waitq_wake(struct waitq *q) {
    if (!q)
        return;
    /* Can run in IRQ context or syscall context; the list is also
     * touched by waitq_sleep, so guard it. No switch inside. */
    uint64_t f = irq_save();
    for (int i = 0; i < q->count; i++) {
        int id = q->waiters[i];
        if (id >= 0 && id < MAX_THREADS &&
            threads[id].state == THREAD_BLOCKED) {
            threads[id].state = THREAD_READY;
            runq_add(id);
        }
    }
    q->count = 0;
    for (int i = 0; i < WAITQ_MAX_WAITERS; i++)
        q->waiters[i] = -1;
    irq_restore(f);
}

void waitq_wake_one(struct waitq *q) {
    if (!q || q->count <= 0)
        return;
    uint64_t f = irq_save();
    int id = q->waiters[0];
    if (id >= 0 && id < MAX_THREADS &&
        threads[id].state == THREAD_BLOCKED) {
        threads[id].state = THREAD_READY;
        runq_add(id);
    }
    waitq_remove(q, id);
    irq_restore(f);
}

/* ---- Timer wait queue (M2, job #94) ---- */

#define TIMER_WAIT_MAX 32

struct timer_waiter {
    int id;               /* blocked thread id */
    uint64_t wake_tick;   /* timer_ticks() value that wakes it */
};

static struct timer_waiter timer_waiters[TIMER_WAIT_MAX];
static int timer_wait_count;

/* Wake every sleeper whose tick has arrived. Runs in timer-IRQ
 * context (via sched_tick), so it only flips states and compacts
 * the list -- never blocks or switches. */
static void timer_tick(void) {
    uint64_t now = timer_ticks();
    int w = 0;
    for (int i = 0; i < timer_wait_count; i++) {
        int id = timer_waiters[i].id;
        if (timer_waiters[i].wake_tick <= now) {
            if (id >= 0 && id < MAX_THREADS &&
                threads[id].state == THREAD_BLOCKED) {
                threads[id].state = THREAD_READY;
                runq_add(id);
            }
            continue;  /* drop the expired entry */
        }
        timer_waiters[w++] = timer_waiters[i];
    }
    timer_wait_count = w;
}

void timer_sleep_until(uint64_t wake_tick) {
    if (wake_tick <= timer_ticks())
        return;
    if (!sched_enabled) {
        /* No scheduler yet: spin on hlt like the old SYS_SLEEP. */
        while (timer_ticks() < wake_tick)
            __asm__ volatile ("hlt");
        return;
    }
    if (timer_wait_count >= TIMER_WAIT_MAX) {
        /* Queue full (cannot happen with 32 threads: at most 32
         * waiters): spin instead of blocking unwakeably. */
        while (timer_ticks() < wake_tick)
            __asm__ volatile ("hlt");
        return;
    }
    /* Capture the calling thread once: `current` changes when
     * thread_yield() switches threads below, so re-reading it would
     * check/block the WRONG thread (the compositor stalled because
     * the launcher's sleep blocked thread 0 instead of thread 1). */
    int me = current;
    /* timer_tick() (IRQ context) compacts this list; guard the
     * enqueue + state change. No switch inside this section. */
    uint64_t f = irq_save();
    timer_waiters[timer_wait_count].id = me;
    timer_waiters[timer_wait_count].wake_tick = wake_tick;
    timer_wait_count++;
    threads[me].state = THREAD_BLOCKED;
    irq_restore(f);
    /* Yield until the timer tick wakes us. thread_yield() returns
     * at once when no other READY thread exists, so halt until the
     * next IRQ instead of spinning. */
    while (threads[me].state == THREAD_BLOCKED) {
        thread_yield();
        __asm__ volatile ("hlt");
    }
    /* Drop our entry if it is still queued (normally timer_tick
     * already removed it when it woke us). Guard it: timer_tick
     * compacts the same list from IRQ context. */
    uint64_t f2 = irq_save();
    for (int i = 0; i < timer_wait_count; i++) {
        if (timer_waiters[i].id == me) {
            for (int j = i; j + 1 < timer_wait_count; j++)
                timer_waiters[j] = timer_waiters[j + 1];
            timer_wait_count--;
            break;
        }
    }
    irq_restore(f2);
}

void sched_tick(void) {
    timer_tick();
    if (sched_enabled)
        thread_yield();
}

void sched_start(void) {
    sched_enabled = 1;
}

void sched_report(void) {
    console_write("Sched: threads=");
    console_write_dec(num_threads);
    console_write(" current=");
    console_write(threads[current].name);
    console_write("\n");
    for (int i = 0; i < MAX_THREADS; i++) {
        if (threads[i].state == THREAD_UNUSED)
            continue;
        console_write("  [");
        console_write_dec(i);
        console_write("] ");
        console_write(threads[i].name);
        console_write(" state=");
        console_write_dec(threads[i].state);
        console_write(" prio=");
        console_write_dec((uint64_t)threads[i].prio);
        console_write("\n");
    }
    for (int level = SCHED_PRIO_MAX; level >= 0; level--) {
        console_write("  runq prio=");
        console_write_dec((uint64_t)level);
        console_write(" len=");
        console_write_dec((uint64_t)runq_len[level]);
        console_write("\n");
    }
}
