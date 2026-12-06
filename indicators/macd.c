#include <stdint.h>

static inline double ema(double prev, double price, int period) {
    double k = 2.0 / (period + 1);
    return price * k + prev * (1 - k);
}

void macd_compute(const double *prices, int n, double *macd, double *signal, double *hist) {
    if (n < 26) return;
    double ema12 = prices[0];
    double ema26 = prices[0];
    double ema9 = 0.0;
    for (int i = 1; i < n; ++i) {
        ema12 = ema(ema12, prices[i], 12);
        ema26 = ema(ema26, prices[i], 26);
        double m = ema12 - ema26;
        if (i == 26) ema9 = m;
        if (i >= 26) {
            ema9 = ema(ema9, m, 9);
            macd[i] = m;
            signal[i] = ema9;
            hist[i] = m - ema9;
        }
    }
}
