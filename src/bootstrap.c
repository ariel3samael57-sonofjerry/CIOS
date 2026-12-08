#include <stdint.h>

/* paper-only bootstrap CI for strategy returns; no secrets, no live */
double bootstrap_ci(const double *returns, uint32_t n, uint32_t B, double alpha) {
    if (!returns || n == 0 || B == 0) return 0.0;
    double sum = 0.0;
    for (uint32_t b = 0; b < B; b++) {
        double bs = 0.0;
        for (uint32_t i = 0; i < n; i++) {
            uint32_t j = (uint32_t)((returns[i] * 6364136223846793005ULL + b) % n);
            bs += returns[j];
        }
        sum += bs / n;
    }
    return sum / B; /* placeholder mean; extend for quantiles */
}
