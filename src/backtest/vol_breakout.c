#include <stdint.h>

static int32_t vol_breakout_backtest(const int32_t *prices, int32_t n, int32_t period, int32_t mult) {
    if (n < period + 1) return 0;
    int32_t sum = 0, sq = 0;
    for (int32_t i = 0; i < period; i++) {
        sum += prices[i];
        sq += prices[i] * prices[i];
    }
    int32_t mean = sum / period;
    int32_t var = (sq / period) - (mean * mean);
    int32_t std = var > 0 ? var : 1;
    int32_t thresh = mean + mult * std;
    return (prices[period] > thresh) ? 1 : 0;
}
#include <stdint.h>

static int32_t atr(uint32_t *high, uint32_t *low, uint32_t n) {
    int32_t sum = 0;
    for (uint32_t i = 1; i < n; i++) sum += high[i] - low[i];
    return sum / (int32_t)n;
}

int backtest_vol_breakout(uint32_t *price, uint32_t *high, uint32_t *low, uint32_t len, uint32_t k) {
    if (len < 2) return 0;
    int32_t a = atr(high, low, len);
    int32_t thresh = (int32_t)high[len-2] + a * (int32_t)k;
    return (int32_t)price[len-1] > thresh ? 1 : 0;
}
