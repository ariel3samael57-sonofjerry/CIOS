#include <math.h>

/* paper-only: no mainnet, no keys, no live */
static double wma(const double *p, int n, int len) {
    double s = 0, w = 0;
    for (int i = 0; i < n && i < len; i++) {
        double wt = n - i;
        s += p[i] * wt;
        w += wt;
    }
    return s / w;
}

double hull_ma(const double *price, int len, int period) {
    if (period < 2 || len < period) return 0.0;
    int h = period / 2;
    double w1 = 2 * wma(price, h, len) - wma(price, period, len);
    int sq = (int)(sqrt(period) + 0.5);
    return wma(&w1, sq, 1);
}
