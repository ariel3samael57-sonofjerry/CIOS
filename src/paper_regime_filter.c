#include <stdbool.h>

bool paper_regime_adx_slope(float slope, float thresh) {
    if (slope > thresh) return true;
    return false;
}
#include <stdint.h>

static double ema(double prev, double x, double alpha) {
    return prev * (1.0 - alpha) + x * alpha;
}

int regime_filter(double price, double ema_fast, double ema_slow) {
    static double ef = 0.0, es = 0.0, slope = 0.0;
    ef = ema(ef, price, 0.1);
    es = ema(es, price, 0.05);
    double new_slope = ef - es;
    slope = ema(slope, new_slope, 0.2);
    return (slope > 0.0) ? 1 : 0;
}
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
