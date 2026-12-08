#include <stdint.h>

typedef int32_t fixed_t;

void simulation_step(fixed_t *state, fixed_t dt, fixed_t input) {
    *state += (input * dt) >> 16;
}
