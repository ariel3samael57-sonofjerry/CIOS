#include <stdint.h>

static inline int32_t ema(int32_t prev, int32_t price, int32_t alpha) {
    return prev + ((price - prev) * alpha >> 8);
}

int keltner_filter(int32_t *close, int32_t *high, int32_t *low, int n, int32_t mult) {
    if (n < 2) return 0;
    int32_t atr = high[0] - low[0];
    int32_t em = close[0];
    for (int i = 1; i < n; i++) {
        atr = ema(atr, high[i] - low[i], 32);
        em = ema(em, close[i], 32);
    }
    int32_t upper = em + ((atr * mult) >> 8);
    int32_t lower = em - ((atr * mult) >> 8);
    return close[n-1] > lower && close[n-1] < upper;
}
