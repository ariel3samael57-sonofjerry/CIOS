#include <stdint.h>

static int ichimoku_signal(uint32_t *high, uint32_t *low, uint32_t *close, int n) {
    if (n < 52) return 0;
    uint32_t tenkan = (high[n-9] + low[n-9]) / 2;
    uint32_t kijun = (high[n-26] + low[n-26]) / 2;
    uint32_t spanA = (tenkan + kijun) / 2;
    uint32_t spanB = (high[n-52] + low[n-52]) / 2;
    if (close[n-1] > spanA && close[n-1] > spanB) return 1;
    if (close[n-1] < spanA && close[n-1] < spanB) return -1;
    return 0;
}

int walkforward_ichimoku(uint32_t *prices, int len) {
    int trades = 0;
    for (int i = 52; i < len; i += 20) {
        trades += ichimoku_signal(prices, prices, prices, i);
    }
    return trades;
}
