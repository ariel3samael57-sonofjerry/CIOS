#include <stdint.h>

static uint32_t permute(uint32_t x, uint32_t seed) {
    return (x * 1103515245U + seed) & 0x7fffffffU;
}

int run_monte_carlo(uint32_t *equity, uint32_t n, uint32_t trials) {
    uint32_t count = 0;
    for (uint32_t t = 0; t < trials; t++) {
        uint32_t s = t;
        uint32_t sum = 0;
        for (uint32_t i = 0; i < n; i++) {
            s = permute(equity[i], s);
            sum += s % 100;
        }
        if (sum > n * 50U) count++;
    }
    return (count * 100U) / trials;
}
