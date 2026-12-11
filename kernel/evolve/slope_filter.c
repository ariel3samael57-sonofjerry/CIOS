#include <stdint.h>

/* linear regression slope for paper evolve indicator */
double cios_slope_filter(const double *x, const double *y, uint32_t n) {
    if (n < 2) return 0.0;
    double sx = 0.0, sy = 0.0, sxy = 0.0, sx2 = 0.0;
    for (uint32_t i = 0; i < n; i++) {
        sx += x[i];
        sy += y[i];
        sxy += x[i] * y[i];
        sx2 += x[i] * x[i];
    }
    double denom = n * sx2 - sx * sx;
    if (denom == 0.0) return 0.0;
    return (n * sxy - sx * sy) / denom;
}
