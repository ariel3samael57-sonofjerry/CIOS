#include <stdint.h>

static inline double trix_ema(double *p, int n, double a) {
    double e = p[0];
    for (int i = 1; i < n; i++) e = a * p[i] + (1 - a) * e;
    return e;
}

double trix(double *price, int len, int period) {
    if (len < period * 3) return 0.0;
    double a = 2.0 / (period + 1);
    double e1 = trix_ema(price, len, a);
    double e2 = trix_ema(&e1, 1, a);
    double e3 = trix_ema(&e2, 1, a);
    return (e3 - e2) / e2 * 100.0;
}
