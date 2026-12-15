#include <stddef.h>

double paper_vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0;
    double v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
#include <stdint.h>
static double vwap_dev(double vwap, double price) {
    if (vwap == 0.0) return 0.0;
    return (price - vwap) / vwap;
}
/* paper krakenbot report: VWAP deviation metric only */
