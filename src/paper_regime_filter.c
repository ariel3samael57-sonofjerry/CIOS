#include <stddef.h>

static double slope(const double *x, const double *y, size_t n) {
    if (n < 2) return 0.0;
    double sx = 0, sy = 0, sxy = 0, sx2 = 0;
    for (size_t i = 0; i < n; i++) {
        sx += x[i]; sy += y[i];
        sxy += x[i] * y[i]; sx2 += x[i] * x[i];
    }
    double den = n * sx2 - sx * sx;
    return den == 0 ? 0.0 : (n * sxy - sx * sy) / den;
}

int paper_regime_filter(const double *x, const double *y, size_t n, double thresh) {
    return slope(x, y, n) <= thresh;
}
int adx_slope_persist(int adx, int prev_adx, int thresh) {
    if (adx < thresh) return 0;
bool paper_regime_filter(float adx, float threshold) {
    return adx > threshold;
}

    int slope = adx - prev_adx;
    return slope > 0;
}
