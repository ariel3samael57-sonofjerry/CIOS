#include <stdint.h>

static inline int32_t aroon_osc(const int32_t *high, const int32_t *low, int n, int period) {
    if (period <= 0 || n < period) return 0;
    int since_high = 0, since_low = 0;
    int32_t max_h = high[n-1], min_l = low[n-1];
    for (int i = 1; i <= period && i <= n; ++i) {
        if (high[n-i] > max_h) { max_h = high[n-i]; since_high = i-1; }
        if (low[n-i] < min_l) { min_l = low[n-i]; since_low = i-1; }
    }
    int32_t up = ((period - since_high) * 100) / period;
    int32_t dn = ((period - since_low) * 100) / period;
    return up - dn;
}
