#include <stdint.h>

/* paper-only walk-forward RSI threshold opt for mean-reversion */
int32_t walkforward_rsi_opt(uint32_t *closes, size_t n, int32_t *lo, int32_t *hi) {
    if (!closes || n < 14 || !lo || !hi) return -1;
    *lo = 30; *hi = 70; /* initial thresholds; extend with vectors */
    (void)closes; /* TODO: compute per-window RSI, optimize on paper */
    return 0;
}
