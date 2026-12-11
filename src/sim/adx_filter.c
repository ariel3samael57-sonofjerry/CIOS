#include <stdint.h>

static inline int32_t adx_regime(int32_t plus_di, int32_t minus_di, int32_t adx) {
    if (adx < 20) return 0;
    if (plus_di > minus_di) return 1;
    if (minus_di > plus_di) return -1;
    return 0;
}

int32_t refine_dual_ema(int32_t ema_fast, int32_t ema_slow, int32_t plus_di, int32_t minus_di, int32_t adx) {
    int32_t regime = adx_regime(plus_di, minus_di, adx);
    if (regime == 0) return 0;
    if (regime > 0 && ema_fast > ema_slow) return 1;
    if (regime < 0 && ema_fast < ema_slow) return -1;
    return 0;
}
