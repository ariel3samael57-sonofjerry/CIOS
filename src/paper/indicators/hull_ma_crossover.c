#include <math.h>

static double wma(const double *p, int n, int len) {
    double num = 0, den = 0;
    for (int i = 0; i < len; i++) {
        double w = i + 1;
        num += p[n - len + i] * w;
        den += w;
    }
    return num / den;
}

double hull_ma(const double *price, int n, int idx) {
    int h = (int)(sqrt(n) + 0.5);
    double w1 = wma(price, idx, n / 2);
    double w2 = wma(price, idx, n);
    double diff[2] = {w1 - w2, w1 - w2};
    return wma(diff, 1, h);
}

int hull_crossover(const double *price, int n, int idx) {
    if (idx < n) return 0;
    double h0 = hull_ma(price, n, idx);
    double h1 = hull_ma(price, n, idx - 1);
    if (h0 > 0 && h1 <= 0) return 1;
    if (h0 < 0 && h1 >= 0) return -1;
    return 0;
}
