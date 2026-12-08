/* paper-only Donchian breakout for walk-forward */
#include <stdint.h>
static inline int donchian_breakout(const uint32_t *hi, const uint32_t *lo,
                                    uint32_t n, uint32_t len) {
    if (n < len) return 0;
    uint32_t up = hi[0], dn = lo[0];
    for (uint32_t i = 1; i < len; ++i) {
        if (hi[i] > up) up = hi[i];
        if (lo[i] < dn) dn = lo[i];
    }
    if (hi[n] > up) return 1;
    if (lo[n] < dn) return -1;
    return 0;
}
