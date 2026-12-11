#include <stdint.h>
static inline int64_t cci(int64_t tp, int64_t sma, int64_t md) {
    if (md == 0) return 0;
    return ((tp - sma) * 10000) / (15 * md);
}
