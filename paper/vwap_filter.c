#include <stdbool.h>

bool vwap_deviation_ok(double price, double vwap, double total_vol, double threshold) {
    if (total_vol <= 0.0 || vwap <= 0.0) return false;
    double dev = (price > vwap) ? (price - vwap) : (vwap - price);
    double pct = dev / vwap;
    return pct <= threshold;
}
#include <stddef.h>

double paper_vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
