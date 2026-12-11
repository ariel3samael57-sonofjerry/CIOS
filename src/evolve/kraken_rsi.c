#include <stdint.h>

static inline int32_t clamp_rsi(int32_t v) {
    return v < 0 ? 0 : (v > 100 ? 100 : v);
}

int32_t kraken_rsi_confluence(int32_t rsi_1m, int32_t rsi_5m, int32_t rsi_15m) {
    rsi_1m = clamp_rsi(rsi_1m);
    rsi_5m = clamp_rsi(rsi_5m);
    rsi_15m = clamp_rsi(rsi_15m);
    int32_t score = 0;
    if ((rsi_1m > 50) == (rsi_5m > 50)) score += 1;
    if ((rsi_5m > 50) == (rsi_15m > 50)) score += 1;
    if ((rsi_1m > 50) == (rsi_15m > 50)) score += 1;
    if (score == 3) score += (rsi_1m + rsi_5m + rsi_15m) / 30;
    return score > 10 ? 10 : score;
}
