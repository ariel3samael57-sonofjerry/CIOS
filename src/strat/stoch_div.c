#include <stdint.h>

static inline uint32_t stoch_k(uint32_t close, uint32_t low, uint32_t high) {
    if (high == low) return 50;
    return 100 * (close - low) / (high - low);
}

int detect_divergence(uint32_t *prices, uint32_t *stoch, size_t n) {
    if (n < 3) return 0;
    if (prices[n-1] > prices[n-2] && stoch[n-1] < stoch[n-2]) return 1; /* bearish */
    if (prices[n-1] < prices[n-2] && stoch[n-1] > stoch[n-2]) return -1; /* bullish */
    return 0;
}
