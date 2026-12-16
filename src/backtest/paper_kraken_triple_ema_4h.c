#include <stdint.h>

static double ema(double prev, double price, int period) {
    double k = 2.0 / (period + 1);
    return price * k + prev * (1 - k);
}

int run_triple_ema_backtest(const double *prices, int n) {
    if (n < 55) return 0;
    double e9 = prices[0], e21 = prices[0], e55 = prices[0];
    for (int i = 1; i < n; i++) {
        e9 = ema(e9, prices[i], 9);
        e21 = ema(e21, prices[i], 21);
        e55 = ema(e55, prices[i], 55);
        if (e9 > e21 && e21 > e55) return 1;
    }
    return 0;
}
