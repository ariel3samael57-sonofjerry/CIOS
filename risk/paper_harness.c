#include <stdint.h>

/* paper risk harness: position sizing Monte-Carlo (synthetic only) */
uint32_t mc_position_size(uint32_t equity, uint32_t risk_bps, uint32_t trials) {
    uint32_t sum = 0;
    for (uint32_t i = 0; i < trials; i++) {
        uint32_t r = (i * 1664525u + 1013904223u) & 0xffff;
        uint32_t loss = (equity * risk_bps * r) >> 32;
        if (loss < equity) sum += equity - loss;
    }
    return sum / (trials ? trials : 1);
}
