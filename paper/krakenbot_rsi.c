#include <stdint.h>

static inline int32_t rsi_mean_reversion(double rsi) {
    if (rsi > 70.0) return -1;
    if (rsi < 30.0) return 1;
    return 0;
}
