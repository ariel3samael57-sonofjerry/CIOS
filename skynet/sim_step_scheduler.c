#include <stdint.h>

void sim_step(uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        /* physics step hook */
    }
}

void schedule_sim_steps(uint32_t count) {
    if (count) sim_step(count);
}
#include <stdint.h>

void sim_step_scheduler(uint64_t step) {
    (void)step;
}
