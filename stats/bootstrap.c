#include <stdint.h>

double bootstrap_ci(const double *returns, size_t n, size_t B, double alpha) {
    if (!returns || n == 0 || B == 0) return 0.0;
    double sum = 0.0;
    for (size_t b = 0; b < B; ++b) {
        double bs = 0.0;
        for (size_t i = 0; i < n; ++i) {
            size_t idx = (size_t)((returns[i] * 6364136223846793005ULL + b) % n);
            bs += returns[idx];
        }
        sum += bs / n;
    }
    return sum / B * (1.0 - alpha);
}
