#include <stdint.h>

void rigid_step(float *pos, float *vel, float dt, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        pos[i] += vel[i] * dt;
        vel[i] *= 0.995f;
    }
}
