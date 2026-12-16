#include <stddef.h>
/* paper-only: testnet indicator, no mainnet no keys no live */
static double slope_filter(const double *x, const double *y, size_t n) {
    if (n < 2) return 0.0;
    double sx = 0, sy = 0, sxy = 0, sx2 = 0;
    for (size_t i = 0; i < n; ++i) {
        sx += x[i]; sy += y[i];
        sxy += x[i] * y[i]; sx2 += x[i] * x[i];
    }
    double den = n * sx2 - sx * sx;
    return den == 0 ? 0.0 : (n * sxy - sx * sy) / den;
}
