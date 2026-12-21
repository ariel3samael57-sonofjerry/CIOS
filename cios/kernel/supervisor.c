#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t pid;
    uint64_t entry;
    uint64_t stack_top;
    uint64_t stack_size;
    bool active;
} cios_task_t;

static cios_task_t g_tasks[16];
static uint32_t g_task_count = 0;

int cios_supervisor_spawn(uint64_t entry, uint64_t stack_size) {
    if (g_task_count >= 16) return -1;
    if (stack_size == 0) return -1;

    cios_task_t *t = &g_tasks[g_task_count];
    t->pid = g_task_count + 1;
    t->entry = entry;
    t->stack_size = stack_size;
    t->stack_top = 0; /* Allocated by memory manager in full kernel */
    t->active = true;

    g_task_count++;
    return (int)t->pid;
}

void cios_supervisor_kill(int pid) {
    if (pid <= 0 || pid > (int)g_task_count) return;
    cios_task_t *t = &g_tasks[pid - 1];
    if (t->active) {
        t->active = false;
    }
}

bool cios_supervisor_is_active(int pid) {
    if (pid <= 0 || pid > (int)g_task_count) return false;
    return g_tasks[pid - 1].active;
}

uint32_t cios_supervisor_count(void) {
    return g_task_count;
}
