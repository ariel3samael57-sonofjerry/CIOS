/* Central Manager for Integrated Improvement System */
#include <stddef.h>
#include <stdint.h>

/* Simple fixed-size task queue */
typedef void (*task_fn)(void *arg);

typedef struct {
    task_fn fn;
    void *arg;
} task_t;

/* Queue capacity */
enum { TASK_QUEUE_CAP = 64 };

static task_t task_queue[TASK_QUEUE_CAP];
static uint32_t queue_head = 0;
static uint32_t queue_tail = 0;

/* Enqueue a task. Returns 0 on success, -1 if full. */
int cm_enqueue(task_fn fn, void *arg) {
    uint32_t next = (queue_tail + 1) % TASK_QUEUE_CAP;
    if (next == queue_head) {
        return -1; /* full */
    }
    task_queue[queue_tail].fn = fn;
    task_queue[queue_tail].arg = arg;
    queue_tail = next;
    return 0;
}

/* Dequeue and execute a single task. Returns 0 if a task was run, -1 if empty. */
int cm_process_one(void) {
    if (queue_head == queue_tail) {
        return -1; /* empty */
    }
    task_t t = task_queue[queue_head];
    queue_head = (queue_head + 1) % TASK_QUEUE_CAP;
    if (t.fn) {
        t.fn(t.arg);
    }
    return 0;
}

/* Process all pending tasks. */
void cm_process_all(void) {
    while (cm_process_one() == 0) {
        /* loop */
    }
}

/* Example no-op task for testing */
static void noop_task(void *arg) {
    (void)arg;
}

/* Initialize manager with a no-op task to ensure queue is usable. */
void cm_init(void) {
    cm_enqueue(noop_task, NULL);
}

