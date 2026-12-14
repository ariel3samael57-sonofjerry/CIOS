#include <stdint.h>

double bootstrap_confidence(const double *returns, size_t n, size_t B, uint64_t seed) {
    if (!returns || n == 0 || B == 0) return 0.0;
    double sum = 0.0;
    for (size_t b = 0; b < B; ++b) {
        double bs = 0.0;
        for (size_t i = 0; i < n; ++i) {
            uint64_t idx = (seed + b * n + i) % n;
            bs += returns[idx];
        }
        sum += bs / n;
    }
    return sum / B;
}
#include <stdint.h>

/* paper-only bootstrap CI for backtest metrics; freestanding C11 */
double bootstrap_ci(double *returns, uint32_t n, uint32_t B, double alpha) {
    if (!returns || n < 2 || B < 1) return 0.0;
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
