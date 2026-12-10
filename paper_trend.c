#include <stddef.h>

static double slope(const double *x, const double *y, size_t n) {
    if (n < 2) return 0.0;
    double sx = 0, sy = 0, sxy = 0, sx2 = 0;
    for (size_t i = 0; i < n; i++) {
        sx += x[i];
        sy += y[i];
        sxy += x[i] * y[i];
        sx2 += x[i] * x[i];
    }
    double den = n * sx2 - sx * sx;
    return den == 0 ? 0.0 : (n * sxy - sx * sy) / den;
}

double paper_trend_filter(const double *prices, size_t len) {
    static double idx[256];
    for (size_t i = 0; i < len && i < 256; i++) idx[i] = (double)i;
    return slope(idx, prices, len < 256 ? len : 256);
}
