#include "linalg.h"

/* Renamed from sim_step (job #3418): the canonical sim_step is the
 * N-body stepper in sim/stepper.c (void sim_step(sim_t*)). This
 * linalg integrator keeps its own name. */
void linalg_sim_step(vec3* pos, vec3* vel, vec3 acc, float dt) {
    *vel = vadd(*vel, vscale(acc, dt));
    *pos = vadd(*pos, vscale(*vel, dt));
}
