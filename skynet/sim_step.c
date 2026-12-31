#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double dt;
    double t;
    double x;
    double v;
} SimState;

void sim_init(SimState *s, double dt) {
    s->dt = dt;
    s->t = 0.0;
    s->x = 0.0;
    s->v = 1.0;
}

void sim_step(SimState *s) {
    /* Simple harmonic oscillator: a = -x */
    double a = -s->x;
    s->v += a * s->dt;
    s->x += s->v * s->dt;
    s->t += s->dt;
}

bool sim_is_valid(const SimState *s) {
    if (s->dt <= 0.0) return false;
    if (s->t < 0.0) return false;
    return true;
}
#include <stdint.h>

double sim_step(double s, double dt) { return s + dt; }

int main(void) {
  if (sim_step(0.0, 1.0) != 1.0) return 1;
  return 0;
}
#include <stdbool.h>

bool skynet_sim_step(double *state, double vel, double dt, double *err_bound) {
  if (!state || !err_bound || dt <= 0.0) return false;
  *state += vel * dt;
  *err_bound = 0.005 * dt;
  return true;
}
void cios_sim_step(void) {
	/* paper-only stub */
	(void)0;
}
#include <stdint.h>

static int32_t step_numerics(int32_t x, int32_t v) {
    int32_t a = (x * 3) - (v / 2);
    return x + v + (a >> 1);
}

int32_t skynet_sim_step(int32_t pos, int32_t vel, uint32_t steps) {
    for (uint32_t i = 0; i < steps; i++) {
        pos = step_numerics(pos, vel);
    }
    return pos;
}
