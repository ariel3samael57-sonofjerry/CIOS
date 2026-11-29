#include "include/kernel.h"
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
};

static struct thread threads[MAX_THREADS];
static int current;
static int num_threads;
static int sched_enabled;

/* Assembly context switch: save old rsp, load new rsp, return */
extern void context_switch(uint64_t *old_rsp, uint64_t new_rsp);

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
    threads[0].rsp   = 0;   /* not used for current */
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
    t->state = THREAD_READY;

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

static int pick_next(void) {
    int start = current;
    for (int n = 0; n < MAX_THREADS; n++) {
        int i = (start + 1 + n) % MAX_THREADS;
        if (threads[i].state == THREAD_READY)
            return i;
    }
    return current;   /* stay on current (or idle) */
}

void thread_yield(void) {
    if (!sched_enabled)
        return;

    int next = pick_next();
    if (next == current)
        return;

    struct thread *old = &threads[current];
    struct thread *nw  = &threads[next];

    if (old->state == THREAD_RUNNING)
        old->state = THREAD_READY;
    nw->state = THREAD_RUNNING;

    int prev = current;
    current = next;
    context_switch(&threads[prev].rsp, nw->rsp);
}

void thread_exit(void) {
    threads[current].state = THREAD_DEAD;
    /* Never return – switch away permanently */
    for (;;) {
        int next = pick_next();
        if (next != current && threads[next].state == THREAD_READY) {
            threads[next].state = THREAD_RUNNING;
            int prev = current;
            current = next;
            context_switch(&threads[prev].rsp, threads[next].rsp);
        }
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
    if (q->count < WAITQ_MAX_WAITERS) {
        int present = 0;
        for (int i = 0; i < q->count; i++) {
            if (q->waiters[i] == current)
                present = 1;
        }
        if (!present)
            q->waiters[q->count++] = current;
    }
    threads[current].state = THREAD_BLOCKED;
    /* Yield until woken. thread_yield() returns at once when no
     * other READY thread exists, so halt until the next IRQ (which
     * may wake us) instead of spinning. */
    while (threads[current].state == THREAD_BLOCKED) {
        thread_yield();
        __asm__ volatile ("hlt");
    }
    waitq_remove(q, current);
}

void waitq_wake(struct waitq *q) {
    if (!q)
        return;
    for (int i = 0; i < q->count; i++) {
        int id = q->waiters[i];
        if (id >= 0 && id < MAX_THREADS &&
            threads[id].state == THREAD_BLOCKED)
            threads[id].state = THREAD_READY;
    }
    q->count = 0;
    for (int i = 0; i < WAITQ_MAX_WAITERS; i++)
        q->waiters[i] = -1;
}

void waitq_wake_one(struct waitq *q) {
    if (!q || q->count <= 0)
        return;
    int id = q->waiters[0];
    if (id >= 0 && id < MAX_THREADS &&
        threads[id].state == THREAD_BLOCKED)
        threads[id].state = THREAD_READY;
    waitq_remove(q, id);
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
                threads[id].state == THREAD_BLOCKED)
                threads[id].state = THREAD_READY;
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
    timer_waiters[timer_wait_count].id = current;
    timer_waiters[timer_wait_count].wake_tick = wake_tick;
    timer_wait_count++;
    threads[current].state = THREAD_BLOCKED;
    /* Yield until the timer tick wakes us. thread_yield() returns
     * at once when no other READY thread exists, so halt until the
     * next IRQ instead of spinning. */
    while (threads[current].state == THREAD_BLOCKED) {
        thread_yield();
        __asm__ volatile ("hlt");
    }
    /* Drop our entry if it is still queued (normally timer_tick
     * already removed it when it woke us). */
    for (int i = 0; i < timer_wait_count; i++) {
        if (timer_waiters[i].id == current) {
            for (int j = i; j + 1 < timer_wait_count; j++)
                timer_waiters[j] = timer_waiters[j + 1];
            timer_wait_count--;
            break;
        }
    }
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
        console_write("\n");
    }
}
