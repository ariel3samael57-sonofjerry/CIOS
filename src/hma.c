/* SPDX-License-Identifier: MIT */
#include <stdint.h>

static double wma(const double *p, int n, int per) {
    double num = 0.0, den = 0.0;
    for (int i = 0; i < per && i < n; ++i) {
        double w = (double)(i + 1);
        num += p[n - per + i] * w;
        den += w;
    }
    return den ? num / den : 0.0;
}

double hma(const double *prices, int len, int period) {
    if (len < period || period < 2) return 0.0;
    int h = period / 2;
    int s = (int)(period * 0.5 + 0.5);
    double w1 = wma(prices, len, h);
    double w2 = wma(prices, len, period);
    double diff = 2.0 * w1 - w2;
    /* single-point WMA(sqrt) */
    return wma(&diff, 1, s);
}
