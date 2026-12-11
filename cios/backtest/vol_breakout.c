#include <stdint.h>

static int32_t vol_breakout_backtest(const int32_t *prices, int32_t n, int32_t lookback, int32_t threshold) {
    if (n < lookback + 1) return 0;
    int32_t wins = 0;
    for (int32_t i = lookback; i < n; ++i) {
        int32_t sum = 0;
        for (int32_t j = i - lookback; j < i; ++j) sum += prices[j];
        int32_t avg = sum / lookback;
        int32_t vol = (prices[i-1] > avg) ? prices[i-1] - avg : avg - prices[i-1];
        if (vol > threshold && prices[i] > prices[i-1]) ++wins;
    }
    return wins;
}
