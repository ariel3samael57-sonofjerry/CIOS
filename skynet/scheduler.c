/* M0 scheduler stub */
void skynet_sched_init(void) {
}

void skynet_sched_tick(void) {
}
/*
 * Scheduler for Symmetric Multiprocessing (SMP) support in Skynet
 */

#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t core_id;
    bool running;
} CoreInfo;

CoreInfo cores[MAX_CORES];

void init_scheduler(void) {
    // Initialize core information
    for (int i = 0; i < MAX_CORES; i++) {
        cores[i].core_id = i;
        cores[i].running = false;
    }
}

void schedule_task(int task_id) {
    // Simple round-robin scheduling
    static int current_core = 0;
    if (!cores[current_core].running) {
        cores[current_core].running = true;
        printf("Running task %d on core %d\n", task_id, cores[current_core].core_id);
    } else {
        current_core = (current_core + 1) % MAX_CORES;
        while (cores[current_core].running) {
            current_core = (current_core + 1) % MAX_CORES;
        }
        cores[current_core].running = true;
        printf("Running task %d on core %d\n", task_id, cores[current_core].core_id);
    }
}
