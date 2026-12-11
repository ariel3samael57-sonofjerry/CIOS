#include <stdint.h>

/* paper-only stochastic crossover filter */
int stoch_crossover_filter(const double *high, const double *low,
                           const double *close, int len, int period,
                           double *out_k, double *out_d) {
    if (len < period || period < 1) return 0;
    double hh = high[0], ll = low[0];
    for (int i = 1; i < period; i++) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    double k = (close[period-1] - ll) / (hh - ll) * 100.0;
    *out_k = k;
    *out_d = k; /* %D placeholder for crossover */
    return (k > 20.0 && k < 80.0) ? 1 : 0;
}
