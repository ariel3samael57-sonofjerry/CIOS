#include <stdint.h>

int donchian_breakout(const uint32_t *high, const uint32_t *low, uint32_t close, uint32_t n) {
    if (n == 0) return 0;
    uint32_t ch = high[0];
    uint32_t cl = low[0];
    for (uint32_t i = 1; i < n; i++) {
        if (high[i] > ch) ch = high[i];
        if (low[i] < cl) cl = low[i];
    }
    if (close > ch) return 1;
    if (close < cl) return -1;
    return 0;
}
