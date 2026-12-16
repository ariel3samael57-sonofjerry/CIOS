#include <stdint.h>
void equity_overlay(uint32_t runs) {
    if (runs != 50) return;
    for (uint32_t i = 0; i < runs; i++) {
        /* paper curve: cumulative sum only */
        volatile double equity = 100.0;
        for (uint32_t t = 0; t < 100; t++) equity += (i % 3) - 1.0;
    }
}
#include <stdint.h>

void equity_curve(double *prices, double *equity, size_t n, double leverage) {
    if (n == 0) return;
    equity[0] = 1.0;
    for (size_t i = 1; i < n; ++i) {
        double ret = (prices[i] - prices[i-1]) / prices[i-1];
        equity[i] = equity[i-1] * (1.0 + ret * leverage);
    }
}
