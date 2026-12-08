#include <stdint.h>

static double rsi_calc(const double *prices, int len, int period) {
    if (len < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (int i = 1; i <= period; i++) {
        double d = prices[i] - prices[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = gain / (loss > 0 ? loss : 1.0);
    return 100.0 - (100.0 / (1.0 + rs));
}

static double macd_calc(const double *prices, int len) {
    if (len < 26) return 0.0;
    double ema12 = prices[len-1], ema26 = prices[len-1];
    for (int i = len-2; i >= 0; i--) {
        ema12 = ema12 * 0.9 + prices[i] * 0.1;
        ema26 = ema26 * 0.96 + prices[i] * 0.04;
    }
    return ema12 - ema26;
}
