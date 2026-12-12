#include <stdint.h>

static inline int32_t aroon_osc(const int32_t *high, const int32_t *low, int32_t period, int32_t idx) {
    if (period <= 0 || idx < period) return 0;
    int32_t since_high = 0, since_low = 0;
    int32_t max_h = high[idx], min_l = low[idx];
    for (int32_t i = 1; i <= period; i++) {
        int32_t j = idx - i;
        if (high[j] > max_h) { max_h = high[j]; since_high = i; }
        if (low[j] < min_l) { min_l = low[j]; since_low = i; }
    }
    int32_t up = ((period - since_high) * 100) / period;
    int32_t dn = ((period - since_low) * 100) / period;
    return up - dn;
}
