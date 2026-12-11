#include <stddef.h>

double cios_vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0;
    double vsum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * volumes[i];
        vsum += volumes[i];
    }
    return (vsum > 0.0) ? (pv / vsum) : 0.0;
}

int cios_vwap_walkforward(const double *prices, const double *volumes, size_t n,
                          size_t window, double *out_vwap, size_t *out_len) {
    if (n < window || window == 0) return 0;
    *out_len = n - window + 1;
    for (size_t i = 0; i < *out_len; ++i) {
        out_vwap[i] = cios_vwap(prices + i, volumes + i, window);
    }
    return 1;
}
