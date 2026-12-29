#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t pid;
    uint64_t priority;
    uint64_t timeslice;
    bool active;
} sched_task_t;

typedef struct {
    sched_task_t tasks[256];
    uint32_t count;
    uint32_t current;
} sched_state_t;

static sched_state_t g_sched = {0};

int sched_init(void) {
    g_sched.count = 0;
    g_sched.current = 0;
    for (uint32_t i = 0; i < 256; i++) {
        g_sched.tasks[i].active = false;
    }
    return 0;
}

int sched_add_task(uint64_t pid, uint64_t priority, uint64_t timeslice) {
    if (g_sched.count >= 256) return -1;
    uint32_t idx = g_sched.count++;
    g_sched.tasks[idx].pid = pid;
    g_sched.tasks[idx].priority = priority;
    g_sched.tasks[idx].timeslice = timeslice;
    g_sched.tasks[idx].active = true;
    return 0;
}

uint64_t sched_next(void) {
    if (g_sched.count == 0) return 0;
    uint32_t next = (g_sched.current + 1) % g_sched.count;
    g_sched.current = next;
    return g_sched.tasks[next].pid;
}

uint32_t sched_count(void) {
    return g_sched.count;
}
