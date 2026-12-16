#include <math.h>

static double ema(double x, double prev, double alpha) {
    return alpha * x + (1 - alpha) * prev;
}

double trix(double *prices, int n, int period) {
    if (n < 3 * period) return 0.0;
    double a = 2.0 / (period + 1);
    double e1 = prices[0], e2 = e1, e3 = e1;
    for (int i = 1; i < n; i++) {
        e1 = ema(prices[i], e1, a);
        e2 = ema(e1, e2, a);
        e3 = ema(e2, e3, a);
    }
    double prev = ema(e2, e3, a);
    return (e3 - prev) / prev * 100.0;
}
