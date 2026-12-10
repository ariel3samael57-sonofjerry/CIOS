#include <stdint.h>

/* paper-only OBV divergence detector for strategy pool */
int32_t obv_divergence_detect(const int32_t *prices, const int32_t *volumes, size_t n) {
    if (n < 2) return 0;
    int32_t obv = 0;
    for (size_t i = 1; i < n; ++i) obv += (prices[i] > prices[i-1] ? volumes[i] : -volumes[i]);
    return (obv > 0) ? 1 : ((obv < 0) ? -1 : 0);
}
