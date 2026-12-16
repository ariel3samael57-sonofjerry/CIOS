#include <stddef.h>

double variance_ratio_test(const double *x, size_t n, size_t k) {
    if (n < 2 || k == 0 || k >= n) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += x[i];
        sum2 += x[i] * x[i];
    }
    double mu = sum / n;
    double var1 = (sum2 / n) - (mu * mu);
    if (var1 <= 0.0) return 0.0;
    double sumk = 0.0;
    for (size_t i = 0; i < n - k + 1; i++) {
        double s = 0.0;
        for (size_t j = 0; j < k; j++) s += x[i + j];
        sumk += s * s;
    }
    double vark = (sumk / (n - k + 1)) - (k * mu * mu);
    return vark / (k * var1);
}
