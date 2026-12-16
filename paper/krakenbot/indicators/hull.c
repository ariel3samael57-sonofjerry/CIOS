#include "hull.h"

static double wma(const double *p, int n) {
    double s = 0, w = 0;
    for (int i = 0; i < n; i++) { s += p[i] * (i + 1); w += (i + 1); }
    return s / w;
}

double hull_ma(const double *price, int len, int period) {
    if (len < period) return 0;
    int h = period / 2;
    int s = (int)(period * 0.5 + 0.5);
    double w1[256], w2[256];
    for (int i = 0; i < len - period + 1; i++) {
        w1[i] = 2 * wma(price + i, h) - wma(price + i, period);
    }
    return wma(w1, s);
}
