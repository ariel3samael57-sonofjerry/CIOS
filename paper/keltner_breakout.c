#include <stdint.h>

static inline int32_t ema(int32_t prev, int32_t price, int32_t alpha) {
    return prev + ((price - prev) * alpha >> 16);
}

int keltner_breakout(int32_t *close, int32_t *high, int32_t *low, int n, int32_t atr_mult) {
    if (n < 20) return 0;
    int32_t em = close[0];
    int32_t atr = high[0] - low[0];
    for (int i = 1; i < n; ++i) {
        em = ema(em, close[i], 0x1062);
        int32_t tr = high[i] - low[i];
        atr = ema(atr, tr, 0x0a3d);
    }
    int32_t upper = em + ((atr * atr_mult) >> 8);
    int32_t lower = em - ((atr * atr_mult) >> 8);
    return (close[n-1] > upper) ? 1 : (close[n-1] < lower) ? -1 : 0;
}
