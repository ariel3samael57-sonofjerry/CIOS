#include <stdint.h>

/* paper-only Monte Carlo position sizing */
void cios_monte_carlo_scenarios(uint32_t *sizes, uint32_t n,
                                uint32_t base, uint32_t vol) {
    uint32_t seed = 0xC105;
    for (uint32_t i = 0; i < n; i++) {
        seed = seed * 1103515245U + 12345U;
        uint32_t r = (seed >> 16) & 0xFFFF;
        sizes[i] = base + ((r * vol) >> 16);
    }
}
