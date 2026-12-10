#include <stdint.h>

static uint64_t sim_ticks;

uint64_t skynet_sim_clock(void) {
    return sim_ticks++;
}
