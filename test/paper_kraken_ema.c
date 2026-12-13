#include <stdint.h>

static double ema(double price, double prev, double alpha) {
    return alpha * price + (1 - alpha) * prev;
}

int walkforward_dual_ema(const double *prices, size_t n,
                         double fast_a, double slow_a, double *equity) {
    if (n < 2) return 0;
    double f = prices[0], s = prices[0];
    *equity = 0.0;
    for (size_t i = 1; i < n; i++) {
        f = ema(prices[i], f, fast_a);
        s = ema(prices[i], s, slow_a);
        if (f > s) *equity += prices[i] - prices[i-1];
    }
    return 1;
}
