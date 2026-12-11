#include <stdint.h>

static double rsi_calc(const double *p, int len, int period) {
    double gain = 0.0, loss = 0.0;
    for (int i = 1; i < len; i++) {
        double d = p[i] - p[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = gain / (loss + 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

double rsi_mean_reversion_backtest(const double *prices, int n, int period) {
    if (n < period + 1) return 0.0;
    double r = rsi_calc(prices, n, period);
    double ret = 0.0;
    if (r > 70.0) ret = -1.0; else if (r < 30.0) ret = 1.0;
    return ret;
}
