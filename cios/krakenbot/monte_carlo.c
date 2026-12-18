#include <stdint.h>

static uint32_t rng_state = 0x12345678;

static uint32_t xorshift32(void) {
    uint32_t x = rng_state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    rng_state = x;
    return x;
}

int run_monte_carlo(uint32_t runs, uint32_t *robust_score) {
    uint64_t sum = 0;
    for (uint32_t i = 0; i < runs; i++) {
        sum += xorshift32() % 100;
    }
    *robust_score = (uint32_t)(sum / runs);
    return 0;
}
