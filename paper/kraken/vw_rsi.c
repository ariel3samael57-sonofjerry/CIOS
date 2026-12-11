#include <stddef.h>

static double avg_gain(const double *p, const double *v, size_t n, size_t per) {
    double g = 0, w = 0;
    for (size_t i = 1; i < n && i <= per; ++i) {
        double d = p[i] - p[i-1];
        if (d > 0) { g += d * v[i]; w += v[i]; }
    }
    return w > 0 ? g / w : 0;
}

static double avg_loss(const double *p, const double *v, size_t n, size_t per) {
    double l = 0, w = 0;
    for (size_t i = 1; i < n && i <= per; ++i) {
        double d = p[i-1] - p[i];
        if (d > 0) { l += d * v[i]; w += v[i]; }
    }
    return w > 0 ? l / w : 0;
}

double vw_rsi(const double *prices, const double *volumes, size_t n, size_t period) {
    if (n <= period || period == 0) return 50.0;
    double ag = avg_gain(prices, volumes, n, period);
    double al = avg_loss(prices, volumes, n, period);
    if (al == 0) return 100.0;
    double rs = ag / al;
    return 100.0 - (100.0 / (1.0 + rs));
}
