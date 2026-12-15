#include <stdint.h>

static inline double stoch_rsi(double rsi, double min_rsi, double max_rsi) {
    if (max_rsi == min_rsi) return 0.0;
    return 100.0 * (rsi - min_rsi) / (max_rsi - min_rsi);
}

double cios_stoch_rsi(uint32_t period, const double *rsi_vals, uint32_t n) {
    if (n < period) return 0.0;
    double minv = rsi_vals[n-period], maxv = minv;
    for (uint32_t i = n-period+1; i < n; ++i) {
        if (rsi_vals[i] < minv) minv = rsi_vals[i];
        if (rsi_vals[i] > maxv) maxv = rsi_vals[i];
    }
    return stoch_rsi(rsi_vals[n-1], minv, maxv);
}
