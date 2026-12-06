#include <stdint.h>

void synth_mean_reversion(uint64_t *out, uint64_t n, uint64_t seed) {
    uint64_t x = seed;
    for (uint64_t i = 0; i < n; i++) {
        x = x * 6364136223846793005ULL + 1;
        int64_t noise = (int64_t)(x >> 32) % 100 - 50;
        int64_t prev = i ? (int64_t)out[i-1] : 10000;
        int64_t val = prev + ((10000 - prev) / 20) + noise;
        if (val < 0) val = 0;
        out[i] = (uint64_t)val;
    }
}
