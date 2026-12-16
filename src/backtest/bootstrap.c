#include <stdint.h>

double bootstrap_ci(const double *returns, size_t n, size_t B, uint64_t seed) {
    if (!returns || n == 0 || B == 0) return 0.0;
    double sum = 0.0;
    for (size_t b = 0; b < B; ++b) {
        double bs = 0.0;
        uint64_t s = seed ^ (b * 6364136223846793005ULL);
        for (size_t i = 0; i < n; ++i) {
            s = s * 6364136223846793005ULL + 1;
            size_t idx = (size_t)(s % n);
            bs += returns[idx];
        }
        sum += bs / n;
    }
    return sum / B;
}
