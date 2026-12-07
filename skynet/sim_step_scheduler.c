#include <stdint.h>

/* Renamed from sim_step (job #3418): the canonical sim_step is the
 * N-body stepper in sim/stepper.c (void sim_step(sim_t*)). This
 * counted-step hook keeps its own name; schedule_sim_steps below is
 * its only caller. */
void sim_step_n(uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        /* physics step hook */
    }
}

void schedule_sim_steps(uint32_t count) {
    if (count) sim_step_n(count);
}
#include <stdint.h>

void sim_step_scheduler(uint64_t step) {
    (void)step;
}
