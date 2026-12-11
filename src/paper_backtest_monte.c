#include <stdint.h>

/* paper-only Monte-Carlo path generator (freestanding C11) */
void mc_paths(uint32_t *paths, uint32_t n_paths, uint32_t n_steps, uint32_t seed) {
    uint32_t s = seed;
    for (uint32_t p = 0; p < n_paths; p++) {
        uint32_t v = 10000; /* start price scaled */
        for (uint32_t t = 0; t < n_steps; t++) {
            s = s * 1664525u + 1013904223u;
            int32_t d = (int32_t)(s >> 16) & 0x3ff;
            v = (uint32_t)((int32_t)v + (d - 512));
            paths[p * n_steps + t] = v;
        }
    }
}
