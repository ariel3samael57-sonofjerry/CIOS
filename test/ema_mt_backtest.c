#include <stdint.h>

int ema_mt_crossover_backtest(uint64_t *closes, size_t n, int tf1, int tf2) {
    if (n < 2 || tf1 >= tf2) return 0;
    int64_t ema1 = closes[0], ema2 = closes[0];
    for (size_t i = 1; i < n; ++i) {
        ema1 = (ema1 * (tf1-1) + closes[i]) / tf1;
        ema2 = (ema2 * (tf2-1) + closes[i]) / tf2;
    }
    return ema1 > ema2 ? 1 : -1;
}
