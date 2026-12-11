#include <stdint.h>

static int ema_align_backtest(const double *closes, size_t n,
                              unsigned tf1, unsigned tf2) {
    if (n < tf2) return 0;
    double ema1 = closes[0], ema2 = closes[0];
    const double a1 = 2.0 / (tf1 + 1), a2 = 2.0 / (tf2 + 1);
    for (size_t i = 1; i < n; ++i) {
        ema1 = closes[i] * a1 + ema1 * (1 - a1);
        ema2 = closes[i] * a2 + ema2 * (1 - a2);
    }
    return ema1 > ema2 ? 1 : -1;
}
