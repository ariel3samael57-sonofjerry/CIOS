#include <stdint.h>

static double rsi_calc(const double *prices, int len, int period) {
    if (len < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (int i = 1; i <= period; i++) {
        double d = prices[i] - prices[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = gain / (loss > 0 ? loss : 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

double paper_rsi_multi(const double *prices, int len, int tf) {
    if (tf < 2) tf = 14;
    return rsi_calc(prices, len, tf);
}
