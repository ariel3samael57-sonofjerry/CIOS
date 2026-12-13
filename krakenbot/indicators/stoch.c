#include <stdint.h>

static double sma(const double *x, int n, int p) {
    double s = 0; for (int i = n-p; i < n; i++) s += x[i]; return s / p;
}

void stoch_osc(const double *high, const double *low, const double *close,
               int len, int k_period, int d_period, double *k, double *d) {
    for (int i = k_period-1; i < len; i++) {
        double hh = high[i], ll = low[i];
        for (int j = i-k_period+1; j <= i; j++) {
            if (high[j] > hh) hh = high[j];
            if (low[j] < ll) ll = low[j];
        }
        k[i] = (hh == ll) ? 50.0 : 100.0 * (close[i] - ll) / (hh - ll);
    }
    for (int i = k_period + d_period - 2; i < len; i++)
        d[i] = sma(k, i+1, d_period);
}

/* paper-only stochastic oscillator, 14-period */
static inline uint32_t stoch_osc(uint32_t close, uint32_t low, uint32_t high) {
    uint32_t range = high - low;
    if (range == 0) return 50;
    uint32_t k = 100 * (close - low) / range;
    if (k > 100) k = 100;
    return k;
}
