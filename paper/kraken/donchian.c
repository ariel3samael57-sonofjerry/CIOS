#include <stdint.h>

static int32_t donchian_breakout(const int32_t *high, const int32_t *low, int32_t price, int n) {
    if (n <= 0) return 0;
    int32_t max_h = high[0];
    int32_t min_l = low[0];
    for (int i = 1; i < n; i++) {
        if (high[i] > max_h) max_h = high[i];
        if (low[i] < min_l) min_l = low[i];
    }
    if (price > max_h) return 1;
    if (price < min_l) return -1;
    return 0;
}
