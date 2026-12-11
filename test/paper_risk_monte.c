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

int monte_carlo_risk(uint32_t trials, uint32_t limit) {
    uint32_t breaches = 0;
    for (uint32_t i = 0; i < trials; i++) {
        uint32_t loss = xorshift() % 10000;
        if (loss > limit) breaches++;
    }
    return breaches;
}
