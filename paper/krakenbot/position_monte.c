#include <stdint.h>
static uint64_t mc_size(uint64_t equity, uint64_t risk_bps, uint32_t trials) {
    uint64_t sum = 0;
    for (uint32_t i = 0; i < trials; i++) sum += (equity * risk_bps) / 10000;
    return sum / trials;
}
