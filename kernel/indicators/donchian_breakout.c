#include <stdint.h>

void donchian_breakout(const int32_t *high, const int32_t *low, int32_t *upper, int32_t *lower, size_t len, size_t period) {
    if (len < period) return;
    for (size_t i = period - 1; i < len; ++i) {
        int32_t max_h = high[i];
        int32_t min_l = low[i];
        for (size_t j = 0; j < period; ++j) {
            if (high[i - j] > max_h) max_h = high[i - j];
            if (low[i - j] < min_l) min_l = low[i - j];
        }
        upper[i] = max_h;
        lower[i] = min_l;
    }
}
