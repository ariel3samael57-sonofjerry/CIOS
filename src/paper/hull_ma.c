#include <stdint.h>

static inline double wma(const double *p, int n) {
    double num = 0, den = 0;
    for (int i = 0; i < n; i++) {
        double w = i + 1;
        num += p[i] * w;
        den += w;
    }
    return num / den;
}

double hull_ma(const double *price, int len, int period) {
    if (len < period) return 0.0;
    int h = period / 2;
    int s = (int)(__builtin_sqrt(period) + 0.5);
    double tmp[64];
    for (int i = 0; i < len - period + 1; i++) {
        tmp[i] = 2 * wma(price + i, h) - wma(price + i, period);
    }
    return wma(tmp, s);
}
