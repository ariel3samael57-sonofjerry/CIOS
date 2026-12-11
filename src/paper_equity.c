#include <stdint.h>

void equity_curve(double *prices, double *equity, size_t n, double leverage) {
    if (n == 0) return;
    equity[0] = 1.0;
    for (size_t i = 1; i < n; ++i) {
        double ret = (prices[i] - prices[i-1]) / prices[i-1];
        equity[i] = equity[i-1] * (1.0 + ret * leverage);
    }
}
