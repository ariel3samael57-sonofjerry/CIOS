#include <stdint.h>

void skynet_timestep_loop(uint64_t steps) {
    for (uint64_t t = 0; t < steps; t++) {
        /* advance simulation state */
    }
}
#include <stdint.h>

/* simulation timestep API stub */
uint64_t skynet_sim_timestep(void) {
    return 0;
}
