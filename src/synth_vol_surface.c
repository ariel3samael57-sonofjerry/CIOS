#include <stdint.h>

void synth_vol_surface(uint32_t n, double *strikes, double *expiries, double *vols) {
    for (uint32_t i = 0; i < n; i++) {
        double k = strikes[i];
        double t = expiries[i];
        vols[i] = 0.2 + 0.05 * (k - 100.0) / 100.0 + 0.01 * t;
        if (vols[i] < 0.05) vols[i] = 0.05;
    }
}
