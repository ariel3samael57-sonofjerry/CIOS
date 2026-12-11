#include <stdint.h>

static int atr_filter(uint32_t *high, uint32_t *low, uint32_t *close, int n, uint32_t atr) {
    if (n < 14) return 0;
    uint32_t tr = high[n] - low[n];
    if (tr > atr * 2) return 1;
    return 0;
}

int vol_breakout_backtest(uint32_t *prices, int len) {
    uint32_t atr = 100;
    int count = 0;
    for (int i = 14; i < len; i++) {
        if (atr_filter(prices, prices, prices, i, atr)) count++;
    }
    return count;
}
