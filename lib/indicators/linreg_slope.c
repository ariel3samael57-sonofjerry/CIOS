#include <stddef.h>

double cios_linreg_slope(const double *x, const double *y, size_t n) {
    double sx = 0, sy = 0, sxy = 0, sx2 = 0;
    for (size_t i = 0; i < n; i++) {
        sx += x[i];
        sy += y[i];
        sxy += x[i] * y[i];
        sx2 += x[i] * x[i];
    }
    double num = n * sxy - sx * sy;
    double den = n * sx2 - sx * sx;
    return den != 0 ? num / den : 0;
}
