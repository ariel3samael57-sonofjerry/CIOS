#include <stdint.h>

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

void mc_paths(double *paths, int n_paths, int steps, double mu, double sigma, uint32_t seed) {
    uint32_t s = seed ? seed : 0x12345678u;
    for (int p = 0; p < n_paths; p++) {
        double pos = 1.0;
        for (int t = 0; t < steps; t++) {
            double r = ((double)(xorshift32(&s) & 0xffff) / 0x10000) * 2.0 - 1.0;
            pos *= 1.0 + mu + sigma * r;
        }
        paths[p] = pos;
    }
}
