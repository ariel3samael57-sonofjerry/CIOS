#include <stdint.h>

static uint64_t rng_state = 0x123456789abcdef0ULL;

static uint64_t lcg_next(void) {
    rng_state = rng_state * 6364136223846793005ULL + 1;
    return rng_state;
}

double mc_inject_noise(double base, double scale) {
    uint64_t r = lcg_next();
    double u = (double)(r >> 11) * (1.0 / 9007199254740992.0);
    double n = (u - 0.5) * 2.0;
    return base + n * scale;
}
