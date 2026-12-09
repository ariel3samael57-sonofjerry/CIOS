#include <stddef.h>

static double rsi(const double *p, size_t n, size_t period) {
    if (n < period + 1) return 50.0;
    double up = 0, dn = 0;
    for (size_t i = 1; i <= period; i++) {
        double d = p[i] - p[i-1];
        if (d > 0) up += d; else dn -= d;
    }
    double rs = up / (dn > 0 ? dn : 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

int rsi_divergence_scan(const double *prices, size_t n, double *out) {
    if (n < 20) return 0;
    double r = rsi(prices, n, 14);
    *out = (r > 70 || r < 30) ? 1.0 : 0.0;
    return 1;
}
