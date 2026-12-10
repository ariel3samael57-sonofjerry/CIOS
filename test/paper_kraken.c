#include <stdint.h>

static int coint_eg_test(const double *x, const double *y, size_t n) {
    if (!x || !y || n < 2) return 0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += x[i] - y[i];
    double mean = sum / n;
    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = (x[i] - y[i]) - mean;
        var += d * d;
    }
    return (var / n) < 1e-6 ? 1 : 0;
}
