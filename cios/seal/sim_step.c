#include <stdint.h>

typedef struct {
    uint64_t current;
    uint64_t max;
    uint64_t dt_ns;
} SimStep;

static void sim_step_init(SimStep *s, uint64_t max_steps, uint64_t dt_ns) {
    s->current = 0;
    s->max = max_steps;
    s->dt_ns = dt_ns;
}

static int sim_step_tick(SimStep *s) {
    if (s->current >= s->max) {
        return 0;
    }
    s->current++;
    return 1;
}

static uint64_t sim_step_elapsed_ns(const SimStep *s) {
    return s->current * s->dt_ns;
}

static void sim_step_reset(SimStep *s) {
    s->current = 0;
}

int main(void) {
    SimStep step;
    sim_step_init(&step, 100, 1000);

    int ticks = 0;
    while (sim_step_tick(&step)) {
        ticks++;
    }

    if (ticks != 100) {
        return 1;
    }

    if (sim_step_elapsed_ns(&step) != 100000) {
        return 1;
    }

    return 0;
}
