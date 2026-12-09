#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

int monte_carlo_paper_portfolio(uint32_t *seed, int trials) {
    int passes = 0;
    for (int i = 0; i < trials; i++) {
        uint32_t r = xorshift32(seed) & 0xffff;
        if (r < 0x8000) passes++;
    }
    return passes;
}
