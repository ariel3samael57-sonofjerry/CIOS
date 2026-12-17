#include <stdint.h>

static uint32_t prng_state = 0x12345678;

static uint32_t prng(void) {
    prng_state = prng_state * 1103515245 + 12345;
    return prng_state;
}

double monte_carlo_paper_risk(double limit, int iters) {
    int breaches = 0;
    for (int i = 0; i < iters; i++) {
        double walk = 0.0;
        for (int j = 0; j < 100; j++) walk += ((prng() & 0xffff) / 65535.0 - 0.5) * 0.01;
        if (walk > limit) breaches++;
    }
    return (double)breaches / iters;
}
#include <stdint.h>

static uint32_t lcg(uint32_t *s) { *s = *s * 1664525u + 1013904223u; return *s; }

int monte_carlo_stress(uint32_t scenarios, uint32_t *loss) {
    if (!loss) return -1;
    uint32_t seed = 0xC105;
    uint64_t sum = 0;
    for (uint32_t i = 0; i < scenarios; i++) {
        uint32_t r = lcg(&seed) & 0xFFFF;
        uint32_t shock = (r * 100u) >> 16;
        sum += shock;
    }
    *loss = (uint32_t)(sum / scenarios);
    return 0;
}
