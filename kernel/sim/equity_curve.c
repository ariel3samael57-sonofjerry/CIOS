#include <stdint.h>

static uint32_t lcg(uint32_t *s) { *s = *s * 1664525u + 1013904223u; return *s; }

void paper_monte_carlo_equity(uint64_t *curve, size_t steps, uint64_t start, uint32_t seed, double mu, double sigma) {
    if (!curve || !steps) return;
    uint32_t s = seed;
    uint64_t eq = start;
    curve[0] = eq;
    for (size_t i = 1; i < steps; i++) {
        uint32_t r = lcg(&s);
        double z = ((double)(r & 0xffff) / 65535.0 - 0.5) * 2.0;
        double ret = mu + sigma * z;
        eq = (uint64_t)((double)eq * (1.0 + ret));
        if (eq < 1) eq = 1;
        curve[i] = eq;
    }
}
