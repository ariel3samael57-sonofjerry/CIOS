#include <stdint.h>

/* paper-only correlation-breakdown detector */
int corr_breakdown_detect(const double *returns_a, const double *returns_b, size_t n, double threshold) {
    if (n < 2) return 0;
    double mean_a = 0, mean_b = 0, cov = 0, var_a = 0, var_b = 0;
    for (size_t i = 0; i < n; i++) {
        mean_a += returns_a[i];
        mean_b += returns_b[i];
    }
    mean_a /= n; mean_b /= n;
    for (size_t i = 0; i < n; i++) {
        double da = returns_a[i] - mean_a;
        double db = returns_b[i] - mean_b;
        cov += da * db; var_a += da * da; var_b += db * db;
    }
    double corr = cov / (var_a * var_b + 1e-12);
    return (corr < threshold) ? 1 : 0;
}
