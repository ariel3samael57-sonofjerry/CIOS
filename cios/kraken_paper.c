#include <stdint.h>

static uint64_t lcg(uint64_t *s) { *s = *s * 6364136223846793005ULL + 1; return *s; }

uint64_t kraken_monte_carlo(uint64_t capital, uint64_t slip_bps, uint32_t trials) {
    uint64_t seed = 0xdeadbeefcafebabeULL;
    uint64_t sum = 0;
    for (uint32_t i = 0; i < trials; i++) {
        uint64_t r = lcg(&seed) % 10000;
        uint64_t eff = (capital * (10000 - slip_bps + (r % (slip_bps * 2)))) / 10000;
        sum += eff;
    }
    return sum / trials;
}
