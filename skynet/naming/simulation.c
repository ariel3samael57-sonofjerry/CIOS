#include <stdint.h>

void rigid_body_step(float *pos, float *vel, float dt) {
    for (int i = 0; i < 3; i++) {
        pos[i] += vel[i] * dt;
    }
}
