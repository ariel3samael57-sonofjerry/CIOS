#include <stdint.h>

static inline double stoch_k(double close, double ll, double hh) {
    if (hh == ll) return 50.0;
    double k = 100.0 * (close - ll) / (hh - ll);
    if (k < 0.0) k = 0.0;
    if (k > 100.0) k = 100.0;
    return k;
}

double stochastic_oscillator(double close, double low, double high, uint32_t period) {
    (void)period;
    return stoch_k(close, low, high);
}
#include <stdint.h>

/* paper-only stochastic crossover for backtest reports */
int stoch_crossover(const double *high, const double *low, const double *close,
                    int len, int k_period, int d_period, int *signal) {
    if (len < k_period + d_period) return 0;
    double k = 0.0, d_prev = 0.0, d = 0.0;
    /* minimal %K/%D stub for crossover detect */
    for (int i = k_period; i < len; i++) {
        double hh = high[i], ll = low[i];
        for (int j = 1; j < k_period; j++) {
            if (high[i-j] > hh) hh = high[i-j];
            if (low[i-j] < ll) ll = low[i-j];
        }
        k = ((close[i] - ll) / (hh - ll)) * 100.0;
        d_prev = d;
        d = (d * (d_period-1) + k) / d_period;
        if (k > d && k_prev <= d_prev) *signal = 1; /* bull cross */
        if (k < d && k_prev >= d_prev) *signal = -1; /* bear cross */
    }
    return 1;
}
