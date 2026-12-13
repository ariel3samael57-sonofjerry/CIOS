#include <stdint.h>

static uint32_t lcg(uint32_t *s) { *s = *s * 1664525u + 1013904223u; return *s; }

void equity_montecarlo(const double *rets, int n, int paths, double *curves) {
    for (int p = 0; p < paths; p++) {
        uint32_t seed = 0x12345678u + (uint32_t)p;
        double eq = 1.0;
        for (int i = 0; i < n; i++) {
            uint32_t r = lcg(&seed);
            double ret = rets[i] + ((r % 1000) - 500) * 0.0001;
            eq *= (1.0 + ret);
            curves[p * n + i] = eq;
        }
    }
}
