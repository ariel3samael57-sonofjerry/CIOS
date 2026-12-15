#include <stdint.h>

static int32_t stoch_osc(uint32_t high, uint32_t low, uint32_t close) {
    uint32_t range = high - low;
    if (range == 0) return 50;
    return ((close - low) * 100) / range;
}

int paper_add_stoch_divergence(uint32_t *pool, size_t n) {
    if (!pool || n < 2) return 0;
    int32_t prev = stoch_osc(pool[0], pool[1], pool[2]);
    for (size_t i = 3; i + 2 < n; i += 3) {
        int32_t cur = stoch_osc(pool[i], pool[i+1], pool[i+2]);
        if ((prev > 80 && cur < 20) || (prev < 20 && cur > 80)) {
            pool[i] |= 0x1; /* mark divergence */
        }
        prev = cur;
    }
    return 1;
}
