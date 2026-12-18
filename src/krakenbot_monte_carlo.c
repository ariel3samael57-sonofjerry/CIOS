#include <stdint.h>

uint64_t kraken_monte_carlo_permutation(uint64_t *returns, size_t n, size_t iters) {
    uint64_t robust = 0;
    for (size_t i = 0; i < iters; i++) {
        uint64_t sum = 0;
        for (size_t j = 0; j < n; j++) {
            size_t p = (j * 1103515245U + 12345U) % n;
            sum += returns[p];
        }
        if (sum > 0) robust++;
    }
    return robust;
}

static uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *s = x;
    return x;
}

int krakenbot_monte_carlo_paper(uint64_t seed, uint32_t paths, uint32_t steps) {
    uint64_t s = seed ? seed : 0x123456789abcdef0ULL;
    for (uint32_t p = 0; p < paths; p++) {
        for (uint32_t t = 0; t < steps; t++) {
            (void)xorshift64(&s);
        }
    }
    return 0;
}
