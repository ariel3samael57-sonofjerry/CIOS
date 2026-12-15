void stepper_step(struct discrete_event_model *m) {
    if (m->next_event_time > m->current_time) {
        m->current_time = m->next_event_time;
    }
    m->event_count++;
}
#include <stdint.h>

typedef struct {
    uint64_t ticks;
    double   dt;
} sim_time_t;

static inline sim_time_t sim_step(sim_time_t t, double dt) {
    t.ticks += 1;
    t.dt = dt;
    return t;
}

static inline int sim_time_valid(sim_time_t t) {
    return t.dt > 0.0 && t.ticks > 0;
}
int cios_step_simulation(int state) {
    return state + 1;
}

int main(void) {
    if (cios_step_simulation(0) != 1) return 1;
    if (cios_step_simulation(41) != 42) return 1;
    return 0;
}
#include <stdint.h>

typedef int32_t fixed_t;

void simulation_step(fixed_t *state, fixed_t dt, fixed_t input) {
    *state += (input * dt) >> 16;
}
