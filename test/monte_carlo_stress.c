#include <stdint.h>

static uint32_t lcg(uint32_t *s) { *s = *s * 1664525u + 1013904223u; return *s; }

int monte_carlo_stress(uint32_t scenarios, uint32_t *loss) {
    if (!loss) return -1;
    uint32_t seed = 0xC105;
    uint64_t sum = 0;
    for (uint32_t i = 0; i < scenarios; i++) {
        uint32_t r = lcg(&seed) & 0xFFFF;
        uint32_t shock = (r * 100u) >> 16;
        sum += shock;
    }
    *loss = (uint32_t)(sum / scenarios);
    return 0;
}
