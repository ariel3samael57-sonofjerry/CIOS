#include <stdint.h>

static uint64_t rng = 0x123456789abcdef0ULL;

static uint64_t mc_next(void) {
    rng = rng * 6364136223846793005ULL + 1;
    return rng;
}

void mc_generate_scenario(uint32_t *prices, size_t n, uint32_t base) {
    for (size_t i = 0; i < n; i++) {
        uint64_t r = mc_next();
        int32_t delta = (int32_t)(r & 0x3ff) - 512;
        prices[i] = (uint32_t)((int32_t)base + delta);
        base = prices[i];
    }
}
