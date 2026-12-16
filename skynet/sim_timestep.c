#include <stdint.h>

static double sim_time = 0.0;

void skynet_sim_timestep(double dt) {
    if (dt > 0.0) {
        sim_time += dt;
    }
}

uint64_t skynet_sim_timestep(void) { return 1; }

#ifdef TEST
#include <assert.h>
int main(void) { assert(skynet_sim_timestep() == 1); return 0; }
#endif
#include <stdint.h>

typedef struct {
    uint64_t step;
    uint64_t dt_ns;
    uint64_t max_steps;
} sim_timestep_t;

void sim_timestep_init(sim_timestep_t *ts, uint64_t dt_ns, uint64_t max_steps) {
    ts->step = 0;
    ts->dt_ns = dt_ns;
    ts->max_steps = max_steps;
}

int sim_timestep_next(sim_timestep_t *ts) {
    if (ts->step >= ts->max_steps) {
        return 0;
    }
    ts->step++;
    return 1;
}

uint64_t sim_timestep_elapsed_ns(const sim_timestep_t *ts) {
    return ts->step * ts->dt_ns;
}
