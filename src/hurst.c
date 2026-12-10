#include <stddef.h>

static double mean(const double *x, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += x[i];
    return s / n;
}

static double std(const double *x, size_t n, double m) {
    double v = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = x[i] - m;
        v += d * d;
    }
    return (n > 1) ? __builtin_sqrt(v / (n - 1)) : 0.0;
}

double hurst_estimator(const double *series, size_t n) {
    if (n < 8) return 0.5;
    double m = mean(series, n);
    double *y = (double *)series; /* caller owns; reuse for delta */
    double rs = 0.0;
    double minp = 0.0, maxp = 0.0, sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += series[i] - m;
        if (sum < minp) minp = sum;
        if (sum > maxp) maxp = sum;
    }
    double r = maxp - minp;
    double s = std(series, n, m);
    if (s <= 0.0) return 0.5;
    rs = r / s;
    return (rs > 0.0) ? (0.5 + 0.5 * (rs - 1.0) / (rs + 1.0)) : 0.5;
}
