#include <stdint.h>

static inline int32_t cci_mean_rev(int32_t tp, int32_t sma, int32_t md) {
    if (md == 0) return 0;
    int64_t num = (int64_t)tp - sma;
    int64_t den = ((int64_t)md * 15) / 1000;
    if (den == 0) return 0;
    return (int32_t)(num / den);
}
