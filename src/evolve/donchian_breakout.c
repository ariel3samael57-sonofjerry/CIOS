#include <stdint.h>

/* paper-only Donchian breakout filter for walk-forward */
int donchian_breakout(const int32_t *hi, const int32_t *lo, int32_t close,
                      int len, int period) {
    if (len < period) return 0;
    int32_t upper = hi[0];
    int32_t lower = lo[0];
    for (int i = 1; i < period; ++i) {
        if (hi[i] > upper) upper = hi[i];
        if (lo[i] < lower) lower = lo[i];
    }
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
