#include <stdbool.h>

bool macd_hist_divergence(const double *prices, int n, double *hist, int hlen) {
    if (n < 26 || hlen < 2) return false;
    double ema12 = prices[0], ema26 = prices[0], macd, signal = 0.0;
    for (int i = 1; i < n; i++) {
        ema12 = ema12 * 0.9167 + prices[i] * 0.0833;
        ema26 = ema26 * 0.9615 + prices[i] * 0.0385;
        macd = ema12 - ema26;
        signal = signal * 0.8 + macd * 0.2;
        if (i >= n - hlen) hist[i - (n - hlen)] = macd - signal;
    }
    return (hist[hlen-2] > 0 && hist[hlen-1] < 0) || (hist[hlen-2] < 0 && hist[hlen-1] > 0);
}
