#include <stdint.h>

int donchian_breakout(const int32_t *high, const int32_t *low, const int32_t *close,
                      int len, int period) {
    if (len < period + 1) return 0;
    int32_t upper = high[len - period - 1];
    int32_t lower = low[len - period - 1];
    for (int i = len - period; i < len - 1; i++) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (close[len - 1] > upper) return 1;
    if (close[len - 1] < lower) return -1;
    return 0;
}
