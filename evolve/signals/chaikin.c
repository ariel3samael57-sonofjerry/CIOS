#include <stdint.h>

static inline int32_t cmf(const int32_t *high, const int32_t *low,
                          const int32_t *close, const int32_t *vol, int n) {
    int64_t num = 0, den = 0;
    for (int i = 0; i < n; i++) {
        int32_t m = ((close[i] - low[i]) - (high[i] - close[i]));
        if (high[i] != low[i])
            num += (int64_t)m * vol[i] / (high[i] - low[i]);
        den += vol[i];
    }
    return den ? (int32_t)(num * 1000 / den) : 0;
}
