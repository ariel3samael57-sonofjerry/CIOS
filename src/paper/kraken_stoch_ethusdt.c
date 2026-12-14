#include <stdint.h>

static int stoch_crossover_backtest(const double *closes, const double *highs, const double *lows, size_t n) {
    if (n < 14) return 0;
    double k_prev = 0.0, d_prev = 0.0;
    for (size_t i = 14; i < n; ++i) {
        double ll = lows[i], hh = highs[i];
        for (size_t j = i-13; j <= i; ++j) {
            if (lows[j] < ll) ll = lows[j];
            if (highs[j] > hh) hh = highs[j];
        }
        double k = 100.0 * (closes[i] - ll) / (hh - ll);
        double d = (k_prev * 2.0 + k) / 3.0;
        if (k_prev < d_prev && k > d) return 1; /* long signal */
        if (k_prev > d_prev && k < d) return -1; /* short signal */
        k_prev = k; d_prev = d;
    }
    return 0;
}
