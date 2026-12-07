#include "linalg.h"

void sim_step(vec3* pos, vec3* vel, vec3 acc, float dt) {
    *vel = vadd(*vel, vscale(acc, dt));
    *pos = vadd(*pos, vscale(*vel, dt));
}
