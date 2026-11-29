#pragma once
#include "types.h"

/*
 * Wait queues (CIOS queue job #93, M2).
 *
 * A wait queue lets a kernel thread sleep efficiently instead of
 * busy-polling: the thread marks itself BLOCKED on a queue and yields
 * the CPU, and whoever owns the awaited event wakes it back to
 * READY with waitq_wake() / waitq_wake_one(). This is the thread
 * scheduler's (kernel/sched.c) blocking primitive; the process-level
 * channel sleep (proc_sleep/proc_wakeup on wchan, kernel/proc.c) is
 * the separate P3 mechanism for processes.
 *
 * This header supersedes the thin waitq.h from queue job #92
 * (ready-for-pr, not on dec1): that header declared an opaque
 * `struct wait_queue` with no definition and no wake function, so
 * nothing could be implemented against it. The struct here is
 * complete, and the API is waitq_sleep / waitq_wake as the M2 job
 * names them. On the Dec 1 cherry-pick, prefer this header over
 * #92's.
 *
 * Rules:
 *   - waitq_sleep() must be called from thread context, never from
 *     an interrupt handler (it blocks). It is a no-op before the
 *     scheduler starts (sched_enabled == 0).
 *   - A blocked thread belongs to exactly one queue at a time: it
 *     cannot sleep on a second queue while blocked on the first.
 *   - waitq_wake() wakes ALL waiters; waitq_wake_one() wakes the
 *     oldest waiter (FIFO). Waking a thread only flips its state to
 *     READY; it runs again when the scheduler picks it.
 *   - M2 is uniprocessor: no locking. Locking / per-CPU queues are
 *     SMP follow-ups (job #688 spec).
 */

#define WAITQ_MAX_WAITERS 32

struct waitq {
    int waiters[WAITQ_MAX_WAITERS];  /* blocked thread ids, FIFO order */
    int count;
};

/* Zero a queue before first use. */
void waitq_init(struct waitq *q);

/* Block the current thread on `q` until woken. Returns when the
 * thread has been woken (state READY) or immediately if the
 * scheduler is not running yet. */
void waitq_sleep(struct waitq *q);

/* Wake every thread blocked on `q` (all become READY). */
void waitq_wake(struct waitq *q);

/* Wake the oldest thread blocked on `q` (one becomes READY). */
void waitq_wake_one(struct waitq *q);
