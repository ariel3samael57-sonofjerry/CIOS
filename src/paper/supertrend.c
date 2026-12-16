#include <stdint.h>

static inline int32_t supertrend_filter(int32_t close, int32_t atr, int32_t mult) {
    static int32_t trend = 0;
    int32_t upper = close + (atr * mult);
    int32_t lower = close - (atr * mult);
    if (close > trend) trend = lower;
    else if (close < trend) trend = upper;
    return trend;
}

int32_t paper_backtest_supertrend(int32_t *closes, int32_t *atrs, int32_t n, int32_t mult) {
    int32_t last = 0;
    for (int32_t i = 0; i < n; i++) {
        last = supertrend_filter(closes[i], atrs[i], mult);
    }
    return last;
}
