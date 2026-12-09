#include <stdint.h>

void synth_regime_prices(double *p, int n, uint32_t seed) {
    double r = 100.0;
    for (int i = 0; i < n; i++) {
        uint32_t s = seed + i;
        int regime = (s >> 8) & 3;
        double drift = (regime == 0) ? 0.001 : (regime == 1) ? -0.0005 : 0.0002;
        r *= 1.0 + drift + ((s & 0xff) - 128) * 0.0001;
        p[i] = r;
    }
}
