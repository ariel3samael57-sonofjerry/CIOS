#include <stdint.h>

uint64_t skynet_monte_carlo_risk(uint64_t scenarios, uint64_t seed) {
    uint64_t sum = 0;
    uint64_t state = seed;
    for (uint64_t i = 0; i < scenarios; i++) {
        state = state * 6364136223846793005ULL + 1;
        uint64_t r = (state >> 32) & 0xFFFF;
        sum += r;
    }
    return sum / scenarios;
}
