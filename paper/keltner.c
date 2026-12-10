#include <stdint.h>

static inline int keltner_breakout(uint64_t close, uint64_t ema, uint64_t atr, uint64_t mult) {
    uint64_t upper = ema + (atr * mult);
    uint64_t lower = ema - (atr * mult);
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}

int paper_vol_band(uint64_t *prices, size_t n, uint64_t *out) {
    if (n < 2) return 0;
    uint64_t ema = prices[0];
    uint64_t atr = prices[1] > prices[0] ? prices[1] - prices[0] : prices[0] - prices[1];
    for (size_t i = 0; i < n; i++) {
        out[i] = keltner_breakout(prices[i], ema, atr, 2);
    }
    return 1;
}
