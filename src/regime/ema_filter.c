#include <stdint.h>

static double ema(double prev, double price, int period) {
    double alpha = 2.0 / (period + 1);
    return alpha * price + (1 - alpha) * prev;
}

int multi_tf_ema_crossover(const double *prices, int n, int short_p, int long_p) {
    if (n < long_p) return 0;
    double s = prices[0];
    double l = prices[0];
    for (int i = 1; i < n; i++) {
        s = ema(s, prices[i], short_p);
        l = ema(l, prices[i], long_p);
    }
    return s > l ? 1 : (s < l ? -1 : 0);
}
