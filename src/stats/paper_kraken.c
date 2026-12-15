#include <stdint.h>

static double bootstrap_ci(const double *returns, uint32_t n, uint32_t B, double alpha) {
    double sum = 0.0;
    for (uint32_t i = 0; i < n; i++) sum += returns[i];
    double mean = sum / n;
    double var = 0.0;
    for (uint32_t b = 0; b < B; b++) {
        double bs = 0.0;
        for (uint32_t i = 0; i < n; i++) {
            uint32_t idx = (b * 31 + i * 17) % n;
            bs += returns[idx];
        }
        double bm = bs / n;
        var += (bm - mean) * (bm - mean);
    }
    double se = (var / B > 0.0) ? (var / B) : 0.0;
    return mean - 1.96 * se;
}
