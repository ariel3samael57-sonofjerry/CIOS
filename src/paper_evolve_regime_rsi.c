#include <stdint.h>

static inline int32_t rsi_divergence(const int32_t *prices, const int32_t *rsi,
                                     size_t len) {
    if (len < 4) return 0;
    int32_t price_low = prices[len-1] < prices[len-2];
    int32_t rsi_high = rsi[len-1] > rsi[len-2];
    if (price_low && rsi_high) return 1;
    int32_t price_high = prices[len-1] > prices[len-2];
    int32_t rsi_low = rsi[len-1] < rsi[len-2];
    if (price_high && rsi_low) return -1;
    return 0;
}
