#include <stddef.h>

double cios_kraken_slope(const double *x, const double *y, size_t n) {
    if (n < 2) return 0.0;
    double sx = 0.0, sy = 0.0, sxy = 0.0, sx2 = 0.0;
    for (size_t i = 0; i < n; i++) {
        sx += x[i];
        sy += y[i];
        sxy += x[i] * y[i];
        sx2 += x[i] * x[i];
    }
    double den = n * sx2 - sx * sx;
    if (den == 0.0) return 0.0;
    return (n * sxy - sx * sy) / den;
}
