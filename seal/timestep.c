#include <stdint.h>

static uint64_t timestep;

uint64_t seal_timestep_advance(uint64_t delta) {
    if (delta == 0) delta = 1;
    timestep += delta;
    return timestep;
}

uint64_t seal_timestep_get(void) {
    return timestep;
}
