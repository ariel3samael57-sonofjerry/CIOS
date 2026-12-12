#include <stdint.h>

typedef struct {
    double pos;
    double vel;
} phys_state;

void sim_step(phys_state *s, double dt, double accel) {
    if (!s || dt <= 0.0) return;
    s->vel += accel * dt;
    s->pos += s->vel * dt;
}

typedef int32_t fixed_t;

void simulation_step(fixed_t *state, fixed_t dt, fixed_t input) {
    *state += (input * dt) >> 16;
}
