#include <stdint.h>
/* paper-only Donchian breakout (no mainnet) */
int donchian_breakout(const int32_t *hi, const int32_t *lo, int n, int32_t p) {
    if (n < 2) return 0;
    int32_t u = hi[0], l = lo[0];
    for (int i = 1; i < n; ++i) { if (hi[i] > u) u = hi[i]; if (lo[i] < l) l = lo[i]; }
    if (p > u) return 1;
    if (p < l) return -1;
    return 0;
}
