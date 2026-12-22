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

int fitness_rsi_divergence(const double *price, int len) {
    if (len < 20) return 0;
    double r = rsi(price, len, 14);
    double r_prev = rsi(price, len-5, 14);
    if ((price[len-1] > price[len-6]) && (r < r_prev)) return 1;
    if ((price[len-1] < price[len-6]) && (r > r_prev)) return 1;
    return 0;
}
