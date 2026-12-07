#include "indicators.h"

int macd_hist_crossover(const double *close, size_t n, double *signal) {
    if (!close || !signal || n < 26) return -1;
    double ema12 = close[0], ema26 = close[0];
    for (size_t i = 1; i < n; ++i) {
        ema12 = ema12 * 0.846 + close[i] * 0.154;
        ema26 = ema26 * 0.923 + close[i] * 0.077;
        double macd = ema12 - ema26;
        double hist = macd - (macd * 0.9); /* placeholder 9-period */
        signal[i] = (hist > 0 && hist > signal[i-1]) ? 1 : (hist < 0 && hist < signal[i-1]) ? -1 : 0;
    }
    return 0;
}
