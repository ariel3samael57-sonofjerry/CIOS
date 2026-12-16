#include <stdint.h>

int donchian_breakout(const int32_t *high, const int32_t *low, int len, int period, int32_t close) {
    if (len < period) return 0;
    int32_t hh = high[0];
    int32_t ll = low[0];
    for (int i = 1; i < period; i++) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    if (close > hh) return 1;
    if (close < ll) return -1;
    return 0;
}
