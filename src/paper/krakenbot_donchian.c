#include <stdint.h>
static int32_t donchian_breakout(const int32_t *hi, const int32_t *lo, int32_t close, int n) {
    int32_t upper = hi[0];
    int32_t lower = lo[0];
    for (int i = 1; i < n; i++) {
        if (hi[i] > upper) upper = hi[i];
        if (lo[i] < lower) lower = lo[i];
    }
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
