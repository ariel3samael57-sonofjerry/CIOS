#include <stdint.h>

static int32_t ema_slope_filter(int32_t price, int32_t ema_fast, int32_t ema_slow, int32_t slope_thresh) {
    int32_t slope_fast = price - ema_fast;
    int32_t slope_slow = ema_fast - ema_slow;
    if (slope_fast > slope_thresh && slope_slow > 0) return 1;
    if (slope_fast < -slope_thresh && slope_slow < 0) return -1;
    return 0;
}

int paper_backtest_dual_ema(const int32_t *prices, int32_t len, int32_t thresh) {
    if (len < 2) return 0;
    int32_t ef = prices[0];
    int32_t es = prices[0];
    int32_t count = 0;
    for (int32_t i = 1; i < len; i++) {
        ef = (ef * 9 + prices[i]) / 10;
        es = (es * 19 + prices[i]) / 20;
        count += ema_slope_filter(prices[i], ef, es, thresh);
    }
    return count;
}
