#include <stdint.h>

static inline int32_t cci(const int32_t *tp, const int32_t sma, const int32_t md) {
    if (md == 0) return 0;
    return (tp[0] - sma) / (md / 100);
}
