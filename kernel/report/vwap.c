#include <stdint.h>

static inline uint64_t vwap(uint64_t *prices, uint64_t *vols, size_t n) {
    uint64_t num = 0, den = 0;
    for (size_t i = 0; i < n; i++) {
        num += prices[i] * vols[i];
        den += vols[i];
    }
    return den ? num / den : 0;
}
