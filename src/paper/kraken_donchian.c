#include <stdint.h>

static inline uint32_t donchian_width(const uint32_t *hi, const uint32_t *lo, uint32_t n) {
    if (n == 0) return 0;
    uint32_t maxh = hi[0], minl = lo[0];
    for (uint32_t i = 1; i < n; ++i) {
        if (hi[i] > maxh) maxh = hi[i];
        if (lo[i] < minl) minl = lo[i];
    }
    return maxh - minl;
}
