#include <stddef.h>

double cios_rolling_beta(const double *a, const double *m, size_t n, size_t w) {
    if (n < w || w < 2) return 0.0;
    double sum_a = 0.0, sum_m = 0.0, sum_am = 0.0, sum_mm = 0.0;
    for (size_t i = n - w; i < n; ++i) {
        sum_a += a[i];
        sum_m += m[i];
        sum_am += a[i] * m[i];
        sum_mm += m[i] * m[i];
    }
    double cov = (sum_am - sum_a * sum_m / w) / (w - 1);
    double var = (sum_mm - sum_m * sum_m / w) / (w - 1);
    return var > 0.0 ? cov / var : 0.0;
}
