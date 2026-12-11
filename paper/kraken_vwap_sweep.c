#include <stdint.h>

/* Paper-only VWAP deviation threshold backtest sweep */
int kraken_vwap_sweep(double *prices, double *volumes, size_t n,
                      double *thresholds, size_t nt, double *results) {
    if (!prices || !volumes || !thresholds || !results || n == 0 || nt == 0)
        return -1;
    double cum_v = 0.0, cum_pv = 0.0;
    for (size_t i = 0; i < n; i++) {
        cum_pv += prices[i] * volumes[i];
        cum_v += volumes[i];
        double vwap = cum_v > 0.0 ? cum_pv / cum_v : 0.0;
        for (size_t j = 0; j < nt; j++) {
            double dev = (prices[i] - vwap) / vwap;
            results[j] += (dev > thresholds[j] || dev < -thresholds[j]) ? 1.0 : 0.0;
        }
    }
    return 0;
}
