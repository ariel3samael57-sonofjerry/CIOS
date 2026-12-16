#include <stdint.h>

static uint32_t rng_state = 0x12345678;

static uint32_t xorshift(void) {
    uint32_t x = rng_state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    rng_state = x;
    return x;
}

int run_monte_carlo_stress(uint32_t iterations, uint32_t limit) {
    uint32_t breaches = 0;
    for (uint32_t i = 0; i < iterations; i++) {
        uint32_t exposure = xorshift() % (limit * 2);
        if (exposure > limit) breaches++;
    }
    return breaches;
}
