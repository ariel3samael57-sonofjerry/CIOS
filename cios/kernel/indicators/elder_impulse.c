#include <stdint.h>

static int32_t elder_impulse(int32_t ema, int32_t macd_hist, int32_t prev) {
    int32_t bull = (ema > prev) && (macd_hist > 0);
    int32_t bear = (ema < prev) && (macd_hist < 0);
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}

int32_t cios_paper_kraken_elder(int32_t *prices, size_t n) {
    if (n < 2) return 0;
    int32_t ema = prices[n-1];
    int32_t hist = prices[n-1] - prices[n-2];
    int32_t prev = prices[n-2];
    return elder_impulse(ema, hist, prev);
}
