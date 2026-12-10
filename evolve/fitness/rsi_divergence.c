#include <math.h>

static double rsi(const double *p, int n, int period) {
    double up = 0, dn = 0;
    for (int i = 1; i < period; i++) {
        double d = p[i] - p[i-1];
        if (d > 0) up += d; else dn -= d;
    }
    double rs = up / (dn + 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

int rsi_divergence(const double *price, int n) {
    if (n < 20) return 0;
    double r1 = rsi(price, n, 14);
    double r2 = rsi(price + n - 14, n, 14);
    if ((price[n-1] > price[n-14]) && (r2 < r1)) return 1;
    if ((price[n-1] < price[n-14]) && (r2 > r1)) return -1;
    return 0;
}
