#include "indicators.h"

int rsi_divergence_scan(const double *prices, size_t n, double *out) {
    if (n < 14) return 0;
    double rsi = compute_rsi(prices, n);
    double prev = compute_rsi(prices, n-1);
    if ((rsi > 70 && prev < 70) || (rsi < 30 && prev > 30)) {
        *out = rsi;
        return 1;
    }
    return 0;
}
