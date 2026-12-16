#include <stddef.h>

double krakenbot_vwap(const double *prices, const double *volumes, size_t n) {
    double sum_pv = 0.0;
    double sum_v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_pv += prices[i] * volumes[i];
        sum_v += volumes[i];
    }
    return sum_v > 0.0 ? sum_pv / sum_v : 0.0;
}

/* VWAP stub: paper/testnet only */
double vwap_indicator(const double *prices, const double *volumes, size_t n) {
    (void)prices;
    (void)volumes;
    (void)n;
    return 0.0;
}
