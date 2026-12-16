#include "evolve.h"

static uint64_t adaptive_period(uint64_t base, uint64_t step) {
    if (step == 0) return base;
    return base + (step % 8);
}

void paper_evolve_adapt(struct evolve_state *s) {
    s->period = adaptive_period(s->base_period, s->step);
}
