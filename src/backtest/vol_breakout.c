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
