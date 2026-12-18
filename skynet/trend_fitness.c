#include <stddef.h>

double skynet_linear_fit(const double *x, const double *y, size_t n, double *slope, double *intercept) {
    if (n < 2) return 0.0;
    double sx = 0, sy = 0, sxx = 0, sxy = 0;
    for (size_t i = 0; i < n; ++i) {
        sx += x[i];
        sy += y[i];
        sxx += x[i] * x[i];
        sxy += x[i] * y[i];
    }
    double den = n * sxx - sx * sx;
    if (den == 0) return 0.0;
    *slope = (n * sxy - sx * sy) / den;
    *intercept = (sy - *slope * sx) / n;
    return 1.0;
}
