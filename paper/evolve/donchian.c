#include <stdint.h>

/* paper-only Donchian breakout (no mainnet, no keys) */
int donchian_breakout(const int32_t *hi, const int32_t *lo, int32_t close,
                      int len, int period) {
    if (len < period) return 0;
    int32_t dhigh = hi[0];
    int32_t dlow = lo[0];
    for (int i = 1; i < period; i++) {
        if (hi[i] > dhigh) dhigh = hi[i];
        if (lo[i] < dlow) dlow = lo[i];
    }
    if (close > dhigh) return 1;
    if (close < dlow) return -1;
    return 0;
}
