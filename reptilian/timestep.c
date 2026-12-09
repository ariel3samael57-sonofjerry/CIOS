#include <stdint.h>

void sim_step(uint64_t *state, uint64_t dt) {
    if (!state) return;
    *state += dt;
}
