#include <stdint.h>
int mean_reversion_backtest(const uint64_t *ticks, size_t n) {
    if (!ticks || n < 2) return 0;
    int64_t sum = 0;
    for (size_t i = 0; i < n; i++) sum += ticks[i];
    int64_t mean = sum / n;
    int crosses = 0;
    for (size_t i = 1; i < n; i++)
        if ((ticks[i-1] > mean) != (ticks[i] > mean)) crosses++;
    return crosses > 0;
}
