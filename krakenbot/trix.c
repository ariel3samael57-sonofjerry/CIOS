#include <stddef.h>

static double ema(const double *x, size_t n, double alpha) {
    double y = x[0];
    for (size_t i = 1; i < n; ++i)
        y = alpha * x[i] + (1 - alpha) * y;
    return y;
}

double trix(const double *price, size_t n, size_t period) {
    if (n < 3 * period) return 0.0;
    double alpha = 2.0 / (period + 1);
    double *e1 = (double *)price; /* reuse for paper */
    double e2 = ema(price, n, alpha);
    double e3 = ema(&e2, 1, alpha);
    double e4 = ema(&e3, 1, alpha);
    return (e4 - e3) / e3 * 100.0;
}
