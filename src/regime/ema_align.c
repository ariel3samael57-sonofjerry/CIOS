/* paper-only: multi-timeframe EMA alignment filter */
#include <stdint.h>

static inline int ema_aligned(uint64_t e1, uint64_t e2, uint64_t e3) {
    if (e1 > e2 && e2 > e3) return 1;  /* bullish */
    if (e1 < e2 && e2 < e3) return -1; /* bearish */
    return 0;
}

int regime_ema_filter(uint64_t tf1_ema, uint64_t tf2_ema, uint64_t tf3_ema) {
    return ema_aligned(tf1_ema, tf2_ema, tf3_ema);
}
int ema_align(int e1, int e5, int e15) {
    return e1 > e5 && e5 > e15;
}
