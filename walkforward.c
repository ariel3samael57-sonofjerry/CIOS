#include <stdint.h>
static int32_t ema_opt(uint32_t *prices, uint32_t n, uint32_t p0, uint32_t p1) {
    int32_t best = 0; uint32_t bp = p0;
    for (uint32_t p = p0; p <= p1; p++) {
        int32_t s = 0;
        for (uint32_t i = p; i < n; i++) {
            int32_t e = (int32_t)prices[i] - (int32_t)prices[i-p];
            s += e > 0 ? 1 : -1;
        }
        if (s > best) { best = s; bp = p; }
    }
    return (int32_t)bp;
}
